"""Shared dashboard spec builders."""
from __future__ import annotations

from typing import Any


def dashboard_spec(title: str, tabs: list[dict]) -> dict[str, Any]:
    return {"template": "dashboard", "params": {"title": title, "tabs": tabs}}


def grade_badge_variant(grade: str) -> str:
    return {"A": "success", "B": "default", "C": "warning", "R": "destructive"}.get(
        grade, "default"
    )
