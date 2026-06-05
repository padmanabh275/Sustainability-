"""Load .env from workspace root or package root."""
from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

PKG_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = PKG_ROOT.parent


def load_project_env() -> Path | None:
    """Load the first .env found (workspace parent, then package dir)."""
    for path in (WORKSPACE_ROOT / ".env", PKG_ROOT / ".env"):
        if path.exists():
            load_dotenv(path)
            return path
    load_dotenv()
    return None
