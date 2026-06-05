"""OpenAI Vision battery photo inspection."""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path

from openai import OpenAI

from schemas import VisualInspectionResult

ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT / "data" / "sample_images"
MANIFEST_PATH = IMAGES_DIR / "manifest.json"
CACHE_PATH = ROOT / "data" / "_state" / "vision_cache.json"
VISION_MODEL = os.getenv("OPENAI_VISION_MODEL", os.getenv("OPENAI_MODEL", "gpt-4o"))

FALLBACK_BY_CONDITION = {
    "healthy": VisualInspectionResult(
        condition="healthy",
        swelling_detected=False,
        corrosion_detected=False,
        casing_damage=False,
        safety_risk="low",
        recommended_action="second_life",
        confidence=0.7,
        plain_summary="The battery pack appears clean and well maintained with no visible safety concerns.",
        findings=["Clean outer casing", "No visible swelling", "Labels appear intact"],
        source="manifest_fallback",
    ),
    "worn": VisualInspectionResult(
        condition="worn",
        swelling_detected=False,
        corrosion_detected=False,
        casing_damage=False,
        safety_risk="low",
        recommended_action="inspect_further",
        confidence=0.7,
        plain_summary="The pack shows wear and tear but no immediate safety red flags.",
        findings=["Surface scratches visible", "Labels faded", "No swelling detected"],
        source="manifest_fallback",
    ),
    "damaged": VisualInspectionResult(
        condition="damaged",
        swelling_detected=False,
        corrosion_detected=True,
        casing_damage=True,
        safety_risk="medium",
        recommended_action="inspect_further",
        confidence=0.75,
        plain_summary="Visible casing damage and corrosion — professional inspection recommended before reuse.",
        findings=["Dents on casing", "Corrosion near terminals", "Structural concern"],
        source="manifest_fallback",
    ),
    "critical": VisualInspectionResult(
        condition="critical",
        swelling_detected=True,
        corrosion_detected=False,
        casing_damage=True,
        safety_risk="high",
        recommended_action="recycle_immediately",
        confidence=0.85,
        plain_summary="Swollen casing detected — this battery must not be reused. Route to recycling immediately.",
        findings=["Bulging/swollen casing", "High safety risk", "Do not attempt second life"],
        source="manifest_fallback",
    ),
}

VISION_PROMPT = """You are inspecting a photo of a vehicle battery pack for visible condition only.
Do NOT guess exact State of Health (SOH) percentage from the image.

Assess: swelling/bulging, corrosion, casing dents/cracks, leakage signs, label condition.

Respond with ONLY a JSON object:
{
  "condition": "healthy|worn|damaged|critical",
  "swelling_detected": true/false,
  "corrosion_detected": true/false,
  "casing_damage": true/false,
  "safety_risk": "low|medium|high",
  "recommended_action": "second_life|inspect_further|recycle_immediately",
  "confidence": 0.0-1.0,
  "plain_summary": "2-3 sentences in plain English for a non-technical user",
  "findings": ["bullet 1", "bullet 2", "bullet 3"]
}"""


def load_manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def get_photo_meta(photo_id: str) -> dict:
    manifest = load_manifest()
    for photo in manifest.get("photos", []):
        if str(photo["id"]) == str(photo_id):
            return photo
    raise KeyError(f"Unknown photo id {photo_id!r}. Choose 1–4.")


def image_to_base64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def image_data_url(path: Path) -> str:
    b64 = image_to_base64(path)
    suffix = path.suffix.lower().lstrip(".")
    mime = "jpeg" if suffix in ("jpg", "jpeg") else suffix
    return f"data:image/{mime};base64,{b64}"


def _load_cache() -> dict:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def _save_cache(photo_id: str, result: dict) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    cache = _load_cache()
    cache[photo_id] = result
    CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")


def _fallback(photo_id: str, expected: str) -> VisualInspectionResult:
    base = FALLBACK_BY_CONDITION.get(expected, FALLBACK_BY_CONDITION["worn"])
    return base.model_copy(update={"photo_id": photo_id})


def _parse_vision_response(data: dict, photo_id: str) -> VisualInspectionResult:
    return VisualInspectionResult(
        photo_id=str(photo_id),
        condition=data.get("condition", "worn"),
        swelling_detected=bool(data.get("swelling_detected")),
        corrosion_detected=bool(data.get("corrosion_detected")),
        casing_damage=bool(data.get("casing_damage")),
        safety_risk=data.get("safety_risk", "medium"),
        recommended_action=data.get("recommended_action", "inspect_further"),
        confidence=float(data.get("confidence", 0.8)),
        plain_summary=data.get("plain_summary", ""),
        findings=list(data.get("findings", [])),
        source="openai_vision",
    )


def inspect_image_base64(
    b64: str,
    *,
    photo_id: str = "upload",
    mime: str = "image/jpeg",
    fallback_condition: str = "worn",
    use_cache: bool = False,
) -> VisualInspectionResult:
    cache_key = f"upload:{photo_id}:{hash(b64) & 0xFFFFFF}"
    if use_cache:
        cached = _load_cache().get(cache_key)
        if cached:
            return VisualInspectionResult(**cached)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        result = _fallback(photo_id, fallback_condition)
        _save_cache(cache_key, result.model_dump())
        return result

    client = OpenAI(api_key=api_key)
    data_url = b64 if b64.startswith("data:") else f"data:{mime};base64,{b64}"

    try:
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[
                {"role": "system", "content": "Reply with a single JSON object only."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": VISION_PROMPT},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                },
            ],
            response_format={"type": "json_object"},
            max_tokens=600,
        )
        raw = (response.choices[0].message.content or "").strip()
        if raw.startswith("```"):
            raw = raw.strip("`").split("\n", 1)[1].rsplit("\n", 1)[0]
        result = _parse_vision_response(json.loads(raw), photo_id)
    except Exception:
        result = _fallback(photo_id, fallback_condition)

    _save_cache(cache_key, result.model_dump())
    return result


def inspect_photo(photo_id: str, *, use_cache: bool = True) -> VisualInspectionResult:
    meta = get_photo_meta(photo_id)
    if use_cache:
        cached = _load_cache().get(str(photo_id))
        if cached:
            return VisualInspectionResult(**cached)

    image_path = IMAGES_DIR / meta["file"]
    if not image_path.exists():
        raise FileNotFoundError(f"Photo not found: {image_path}")

    suffix = image_path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if suffix in ("jpg", "jpeg") else f"image/{suffix}"
    result = inspect_image_base64(
        image_to_base64(image_path),
        photo_id=str(photo_id),
        mime=mime,
        fallback_condition=meta.get("expected_condition", "worn"),
        use_cache=False,
    )
    _save_cache(str(photo_id), result.model_dump())
    return result
