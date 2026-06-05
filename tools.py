"""MCP tool implementations for automotive sustainability."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import adapters
from env_loader import load_project_env
from models.disassembly_planner import plan_disassembly
from models.lifecycle import route_component, route_component_with_vision
from models.vision_inspector import (
    get_photo_meta,
    image_data_url,
    inspect_image_base64,
    inspect_photo,
    load_manifest,
)
from schemas import VisualInspectionResult
from models.passport_generator import generate_from_bom, passport_to_dict
from models.recyclability_scorer import evaluate_variant, score_design, suggest_improvements

ROOT = Path(__file__).parent
DATA_ROOT = ROOT / "data"
BOM_PATH = DATA_ROOT / "sample_bom" / "ev_battery_pack.json"
VARIANTS_PATH = DATA_ROOT / "design_variants" / "variants.json"

load_project_env()

KEY_RE = re.compile(r"^[a-zA-Z0-9_\-]+$")
CRUD_OPS = {"read", "write", "append", "delete", "list"}


def _safe_key(key: str) -> str:
    if not KEY_RE.fullmatch(key or ""):
        raise ValueError(f"Invalid key {key!r}: only [a-zA-Z0-9_-] allowed.")
    return key


def _safe_component(component: str) -> str:
    if not KEY_RE.fullmatch(component or ""):
        raise ValueError(f"Invalid component id {component!r}.")
    return component


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_component_data(
    component: str,
    resource: str | None = None,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    component = _safe_component(component)
    adapter = adapters.get(component)
    res = resource or adapter.default_resource
    raw = adapter.fetch(res, params or {})
    envelope = adapter.normalise(raw, res)
    envelope.setdefault("meta", {}).update(
        {"fetched_at": _now_iso(), "source": adapter.source_label}
    )
    return envelope


def sustainability_crud(
    op: str,
    component: str,
    key: str | None = None,
    payload: Any = None,
) -> dict[str, Any]:
    if op not in CRUD_OPS:
        raise ValueError(f"Unknown op {op!r}; allowed: {sorted(CRUD_OPS)}")
    component = _safe_component(component)
    comp_dir = DATA_ROOT / component
    comp_dir.mkdir(parents=True, exist_ok=True)

    if op == "list":
        return {"keys": sorted(p.stem for p in comp_dir.glob("*.json"))}

    if not key:
        raise ValueError("op requires a `key`.")
    key = _safe_key(key)
    is_jsonl = op == "append"
    target = comp_dir / (f"{key}.jsonl" if is_jsonl else f"{key}.json")

    if op == "read":
        if not target.exists():
            json_path = comp_dir / f"{key}.json"
            jsonl_path = comp_dir / f"{key}.jsonl"
            if jsonl_path.exists():
                lines = jsonl_path.read_text(encoding="utf-8").splitlines()
                return {"value": [json.loads(ln) for ln in lines if ln.strip()], "format": "jsonl"}
            if json_path.exists():
                return {"value": json.loads(json_path.read_text(encoding="utf-8"))}
            return {"value": None}
        return {"value": json.loads(target.read_text(encoding="utf-8"))}

    if op == "write":
        target.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        _audit(component, op, key, target)
        return {"path": str(target.relative_to(ROOT)), "size": target.stat().st_size}

    if op == "append":
        with target.open("a", encoding="utf-8") as fh:
            if isinstance(payload, list):
                for row in payload:
                    fh.write(json.dumps(row, default=str) + "\n")
                count = len(payload)
            else:
                fh.write(json.dumps(payload, default=str) + "\n")
                count = 1
        _audit(component, op, key, target)
        n = sum(1 for _ in target.open("r", encoding="utf-8"))
        return {"path": str(target.relative_to(ROOT)), "lines": n, "appended": count}

    if op == "delete":
        deleted = False
        for ext in (".json", ".jsonl"):
            p = comp_dir / f"{key}{ext}"
            if p.exists():
                p.unlink()
                deleted = True
        if deleted:
            _audit(component, op, key, comp_dir / key)
        return {"deleted": deleted}

    raise AssertionError("unreachable")


def _audit(component: str, op: str, key: str, path: Path) -> None:
    comp_dir = DATA_ROOT / component
    log = comp_dir / "history.jsonl"
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": _now_iso(), "op": op, "key": key, "path": str(path)}) + "\n")


def list_components() -> list[dict[str, str]]:
    return adapters.list_adapters()


def get_dashboard_spec(component: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    envelope = fetch_component_data(component, params=params)
    adapter = adapters.get(component)
    return adapter.default_dashboard(envelope)


def route_component_tool(component_id: str) -> dict[str, Any]:
    return route_component(_safe_component(component_id))


def list_sample_photos() -> list[dict[str, str]]:
    manifest = load_manifest()
    return [
        {
            "id": p["id"],
            "label": p["label"],
            "linked_component": p["linked_component"],
        }
        for p in manifest.get("photos", [])
    ]


def inspect_battery_photo(photo_id: str) -> dict[str, Any]:
    meta = get_photo_meta(photo_id)
    vision = inspect_photo(photo_id)
    image_path = ROOT / "data" / "sample_images" / meta["file"]
    return {
        "photo": {
            **meta,
            "data_url": image_data_url(image_path) if image_path.exists() else "",
        },
        "vision": vision.model_dump(),
    }


def route_with_photo(photo_id: str) -> dict[str, Any]:
    inspection = inspect_battery_photo(photo_id)
    meta = inspection["photo"]
    vision = VisualInspectionResult(**inspection["vision"])
    lifecycle = route_component_with_vision(meta["linked_component"], vision)
    return {
        "photo_id": photo_id,
        "photo_label": meta["label"],
        "inspection": inspection,
        "lifecycle": lifecycle,
    }


def _normalize_uploaded_file(files: list) -> dict[str, str]:
    if not files:
        raise ValueError("No file uploaded. Drop a JPG or PNG photo of your battery.")
    raw = files[0]
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            pass
    if not isinstance(raw, dict):
        raise ValueError(f"Unexpected upload format: {type(raw).__name__}")
    data = raw.get("data", "")
    if not data:
        raise ValueError("Uploaded file has no image data.")
    return {
        "data": data,
        "mime": raw.get("type", "image/jpeg"),
        "name": raw.get("name", "upload.jpg"),
    }


def process_uploaded_photo(files: list, component_id: str = "synthetic_demo") -> dict[str, Any]:
    """Vision + lifecycle for an in-browser uploaded photo (Option C)."""
    component_id = _safe_component(component_id)
    uploaded = _normalize_uploaded_file(files)
    b64 = uploaded["data"]
    mime = uploaded["mime"]
    if b64.startswith("data:"):
        header, b64 = b64.split(",", 1)
        mime = header.split(";")[0].replace("data:", "")
    data_url = f"data:{mime};base64,{b64}"
    vision = inspect_image_base64(b64, photo_id="upload", mime=mime)
    lifecycle = route_component_with_vision(component_id, vision)
    return {
        "photo": {"label": uploaded["name"], "data_url": data_url},
        "vision": vision.model_dump(),
        "lifecycle": lifecycle,
    }


def process_sample_for_app(photo_id: str, component_id: str = "synthetic_demo") -> dict[str, Any]:
    """Vision + lifecycle for a sample photo with user-selected data profile (Option C)."""
    component_id = _safe_component(component_id)
    inspection = inspect_battery_photo(photo_id)
    vision = VisualInspectionResult(**inspection["vision"])
    lifecycle = route_component_with_vision(component_id, vision)
    return {
        "photo": inspection["photo"],
        "vision": inspection["vision"],
        "lifecycle": lifecycle,
    }


def plan_disassembly_tool(component_id: str = "ev_battery_pack") -> dict[str, Any]:
    bom = json.loads(BOM_PATH.read_text(encoding="utf-8"))
    plan = plan_disassembly(bom, component_id)
    return plan.model_dump()


def generate_passport(component_id: str = "ev_battery_pack", soh_meta: dict | None = None) -> dict[str, Any]:
    bom = json.loads(BOM_PATH.read_text(encoding="utf-8"))
    passport = generate_from_bom(bom, component_id, soh_meta=soh_meta)
    return passport_to_dict(passport)


def evaluate_design(variant_id: str) -> dict[str, Any]:
    data = json.loads(VARIANTS_PATH.read_text(encoding="utf-8"))
    for v in data["variants"]:
        if v["variant_id"] == variant_id:
            result = evaluate_variant({**v, "recyclability_score": score_design(v)})
            return result.model_dump()
    raise KeyError(f"Unknown variant {variant_id!r}")


def suggest_design_improvements(variant_id: str) -> dict[str, Any]:
    variant = evaluate_design(variant_id)
    suggestions = suggest_improvements(evaluate_variant(variant))
    return {"variant_id": variant_id, "current_score": variant["recyclability_score"], "suggestions": suggestions}
