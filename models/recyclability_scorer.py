"""Rule-based recyclability scoring."""
from __future__ import annotations

from typing import Any

from schemas import DesignVariant


def score_design(data: dict[str, Any]) -> float:
    score = 50.0
    if data.get("mono_material"):
        score += 10
    score -= data.get("adhesives", 0) * 5
    score -= data.get("welded_joints", 0) * 8
    score += min(15, data.get("fasteners", 0) * 3)
    score -= data.get("mixed_polymers", 0) * 10
    return max(0.0, min(100.0, round(score, 1)))


def evaluate_variant(data: dict[str, Any]) -> DesignVariant:
    score = score_design(data)
    return DesignVariant(
        variant_id=data.get("variant_id", "unknown"),
        name=data.get("name", "Unknown"),
        description=data.get("description", ""),
        fasteners=data.get("fasteners", 0),
        adhesives=data.get("adhesives", 0),
        welded_joints=data.get("welded_joints", 0),
        mono_material=data.get("mono_material", False),
        mixed_polymers=data.get("mixed_polymers", 0),
        recyclability_score=score,
    )


def suggest_improvements(variant: DesignVariant) -> list[str]:
    suggestions = []
    if variant.adhesives > 0:
        suggestions.append(
            f"Replace {variant.adhesives} adhesive bond(s) with snap-fit or bolted joints (+{variant.adhesives * 5} pts)"
        )
    if variant.welded_joints > 0:
        suggestions.append(
            f"Convert {variant.welded_joints} welded joint(s) to removable fasteners (+{variant.welded_joints * 8} pts)"
        )
    if not variant.mono_material:
        suggestions.append("Standardize casing to a single polymer grade (+10 pts)")
    if variant.mixed_polymers > 0:
        suggestions.append(
            f"Reduce mixed polymer count from {variant.mixed_polymers} to 1 (+{(variant.mixed_polymers - 1) * 10} pts)"
        )
    if variant.fasteners < 4:
        suggestions.append("Add standardized M6 bolt pattern for module separation (+9 pts)")
    if not suggestions:
        suggestions.append("Design already meets recyclability targets.")
    return suggestions
