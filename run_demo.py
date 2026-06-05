"""Start smoke tests and the talk-to-app UI."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    print("Running adapter smoke tests...")
    subprocess.run([sys.executable, str(ROOT / "smoke_adapters.py"), "--full"], check=False)
    print("\nStarting Guided Flow UI for non-technical users (Ctrl+C to stop)...")
    print("(Advanced: python ui/prompt_to_app.py for power users)\n")
    subprocess.run([sys.executable, str(ROOT / "ui" / "guided_flow.py")])


if __name__ == "__main__":
    main()
