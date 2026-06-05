"""Quick test for Step 0 vision flow."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import tools
from ui.guided_dashboard import build_journey_spec, build_photo_gallery_spec, build_vision_result_spec
from ui.dashboard_builder import write_app

ins = tools.inspect_battery_photo("4")
routed = tools.route_with_photo("4")
print("vision condition:", ins["vision"]["condition"])
print("grade after merge:", routed["lifecycle"]["grade"]["grade"])
print("routing_reason:", routed["lifecycle"]["routing_reason"][:100])

spec = build_vision_result_spec(ins["photo"], ins["vision"])
write_app(spec)
print("vision dashboard ok")

journey = build_journey_spec(
    "nasa_b0005",
    vision={**ins["vision"], "photo_id": "4"},
    lifecycle=routed["lifecycle"],
)
print("journey tabs:", len(journey["params"]["tabs"]))
gallery = build_photo_gallery_spec()
print("gallery rows:", len(gallery["params"]["tabs"][0]["widgets"][1]["rows"]))
