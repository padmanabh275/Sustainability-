"""Generate 4 demo battery photos for vision inspection Step 0."""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Install Pillow: pip install Pillow")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "sample_images"

PHOTOS = [
    {
        "id": "1",
        "file": "photo_1_healthy.jpg",
        "label": "Clean pack — looks well maintained",
        "linked_component": "synthetic_demo",
        "expected_condition": "healthy",
        "bg": (34, 139, 34),
        "title": "HEALTHY BATTERY PACK",
        "detail": "Clean casing · No swelling · Labels intact",
    },
    {
        "id": "2",
        "file": "photo_2_worn.jpg",
        "label": "Worn pack — scratches and faded labels",
        "linked_component": "synthetic_demo",
        "expected_condition": "worn",
        "bg": (180, 140, 50),
        "title": "WORN BATTERY PACK",
        "detail": "Surface scratches · Faded labels · No swelling",
    },
    {
        "id": "3",
        "file": "photo_3_damaged.jpg",
        "label": "Damaged casing — dents and corrosion spots",
        "linked_component": "nasa_b0005",
        "expected_condition": "damaged",
        "bg": (160, 80, 40),
        "title": "DAMAGED BATTERY PACK",
        "detail": "Dents on casing · Corrosion near terminals",
    },
    {
        "id": "4",
        "file": "photo_4_swollen.jpg",
        "label": "Swollen casing — safety concern",
        "linked_component": "nasa_b0005",
        "expected_condition": "critical",
        "bg": (180, 40, 40),
        "title": "SWOLLEN BATTERY PACK",
        "detail": "Bulging casing · URGENT — do not reuse",
    },
]


def draw_battery_pack(draw: ImageDraw.ImageDraw, w: int, h: int, swollen: bool = False) -> None:
    margin = 60
    top = 120
    bot = h - 80
    left = margin
    right = w - margin
    if swollen:
        mid_y = (top + bot) // 2
        draw.ellipse([left - 20, mid_y - 60, right + 20, mid_y + 60], fill=(60, 60, 60), outline=(30, 30, 30), width=4)
        draw.rectangle([left, top, right, bot], fill=(80, 80, 80), outline=(40, 40, 40), width=3)
    else:
        draw.rectangle([left, top, right, bot], fill=(70, 70, 75), outline=(45, 45, 50), width=4)
    for i in range(4):
        cx = left + 40 + i * ((right - left - 80) // 3)
        draw.rectangle([cx, top + 30, cx + 50, bot - 30], fill=(90, 90, 95), outline=(50, 50, 55))


def generate_photo(meta: dict) -> None:
    w, h = 640, 480
    img = Image.new("RGB", (w, h), meta["bg"])
    draw = ImageDraw.Draw(img)
    swollen = meta["expected_condition"] == "critical"
    damaged = meta["expected_condition"] == "damaged"

    draw_battery_pack(draw, w, h, swollen=swollen)

    if damaged:
        draw.ellipse([80, 200, 140, 260], fill=(120, 60, 20), outline=(80, 40, 10))
        draw.rectangle([w - 160, 280, w - 100, 340], fill=(100, 50, 15))

    if meta["expected_condition"] == "worn":
        for x in range(100, w - 100, 40):
            draw.line([(x, 150), (x + 20, 170)], fill=(100, 90, 70), width=2)

    try:
        font_lg = ImageFont.truetype("arial.ttf", 28)
        font_sm = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    draw.text((w // 2, 30), meta["title"], fill=(255, 255, 255), anchor="mm", font=font_lg)
    draw.text((w // 2, h - 40), meta["detail"], fill=(240, 240, 240), anchor="mm", font=font_sm)

    out_path = OUT_DIR / meta["file"]
    img.save(out_path, "JPEG", quality=85)
    print(f"  wrote {out_path.name}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for meta in PHOTOS:
        generate_photo(meta)
    manifest = {"photos": [{k: v for k, v in p.items() if k not in ("bg", "title", "detail")} for p in PHOTOS]}
    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"  wrote {manifest_path.name}")


if __name__ == "__main__":
    main()
