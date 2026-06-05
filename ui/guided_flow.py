"""Guided sustainability flow for non-technical users.

Run:
    python ui/guided_flow.py

Option 1 starts with a battery photo check (Step 0), then continues the full journey.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from env_loader import load_project_env

load_project_env()

import tools
from ui.dashboard_builder import (
    GENERATED,
    PrefabServer,
    restore_backup,
    save_backup,
    tail_log,
    write_app,
)
from ui.guided_dashboard import (
    build_battery_health_spec,
    build_help_spec,
    build_journey_spec,
    build_photo_gallery_spec,
    build_simple_view,
    build_vision_result_spec,
    build_welcome_spec,
)

HERE = Path(__file__).parent

MENU = """
╔══════════════════════════════════════════════════════════╗
║       Battery Sustainability Guide                       ║
╠══════════════════════════════════════════════════════════╣
║  1  START HERE — Pick a battery photo (Step 0)           ║
║      AI checks the image, then shows your full journey   ║
║  2  Full journey — Sample fleet battery (no photo)       ║
║  3  Full journey — Lab-tested battery (no photo)         ║
║  4  Quick health check — Sample fleet battery            ║
║  5  Quick health check — Lab-tested battery              ║
║  6  What is inside the battery? (material passport)      ║
║  7  How do we take it apart? (recycling steps)           ║
║  8  Which design is easier to recycle?                  ║
║  9  Help — explain the terms                             ║
║  0  Show welcome screen again                            ║
║  quit  Exit                                              ║
╚══════════════════════════════════════════════════════════╝
"""

PHOTO_MENU = """
  Sample battery photos:
    1  Clean pack — looks well maintained
    2  Worn pack — scratches and faded labels
    3  Damaged casing — dents and corrosion spots
    4  Swollen casing — safety concern (recycle)
"""


def render_spec(spec: dict, server: PrefabServer, log_path: Path) -> bool:
    save_backup()
    write_app(spec)
    server.restart()
    time.sleep(1.5)
    log_tail = tail_log(log_path, 30)
    broken = (server._proc and server._proc.poll() is not None) or "traceback" in log_tail.lower()
    if broken:
        print("  Something went wrong updating the screen — reverting.")
        if restore_backup():
            server.restart()
        return False
    print("  ✓ Screen updated — check your browser.")
    return True


def run_photo_check_flow(server: PrefabServer, log_path: Path) -> None:
    render_spec(build_photo_gallery_spec(), server, log_path)
    print(PHOTO_MENU)
    photo_id = input("\nWhich battery photo? (1-4): ").strip()
    if photo_id not in {"1", "2", "3", "4"}:
        print("  Please enter 1, 2, 3, or 4.")
        return

    print("  Analysing photo with AI vision...")
    try:
        inspection = tools.inspect_battery_photo(photo_id)
        routed = tools.route_with_photo(photo_id)
    except Exception as e:
        print(f"  Error: {e}")
        return

    photo = inspection["photo"]
    vision = inspection["vision"]
    lifecycle = routed["lifecycle"]
    component_id = lifecycle["component_id"]

    render_spec(build_vision_result_spec(photo, vision), server, log_path)
    print("\n  Review the photo findings in your browser.")
    input("  Press Enter to continue to your full battery journey...")

    vision_with_id = {**vision, "photo_id": photo_id}
    render_spec(
        build_journey_spec(component_id, vision=vision_with_id, lifecycle=lifecycle),
        server,
        log_path,
    )


def handle_choice(choice: str, server: PrefabServer, log_path: Path) -> bool | None:
    """Return None to exit, False to continue loop without render, True after render."""
    choice = choice.strip().lower()
    if choice in {"quit", "exit", "q"}:
        return None
    if choice == "1":
        run_photo_check_flow(server, log_path)
        return False
    if choice == "0":
        return build_welcome_spec()
    if choice == "2":
        return build_journey_spec("synthetic_demo")
    if choice == "3":
        return build_journey_spec("nasa_b0005")
    if choice == "4":
        return build_battery_health_spec("1")
    if choice == "5":
        return build_battery_health_spec("2")
    if choice == "6":
        return build_simple_view("passport")
    if choice == "7":
        return build_simple_view("disassembly")
    if choice == "8":
        return build_simple_view("design")
    if choice == "9":
        return build_help_spec()
    raise ValueError(f"Unknown choice '{choice}'. Type a number 0–9 or 'quit'.")


def main() -> None:
    print(MENU)
    print("Open http://127.0.0.1:5175 in your browser.\n")

    log_path = HERE / "prefab_server.log"
    log_path.write_text("")
    server = PrefabServer(GENERATED, log_path)
    server.start()
    time.sleep(1.5)

    render_spec(build_welcome_spec(), server, log_path)

    try:
        while True:
            print(MENU)
            choice = input("Enter your choice: ").strip()
            if not choice:
                continue
            try:
                result = handle_choice(choice, server, log_path)
                if result is None:
                    break
                if result is False:
                    continue
                render_spec(result, server, log_path)
            except Exception as e:
                print(f"  {e}")
    except KeyboardInterrupt:
        pass
    finally:
        print("\nGoodbye.")
        server.stop()


if __name__ == "__main__":
    main()
