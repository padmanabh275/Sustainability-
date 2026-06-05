"""Remaining useful life estimation."""
from __future__ import annotations


def estimate_rul_cycles(soh_pct: float, fade_rate: float, threshold: float = 70.0) -> int:
    if fade_rate <= 0 or soh_pct <= threshold:
        return 0
    remaining_capacity_pct = soh_pct - threshold
    fade_per_cycle = fade_rate * 100 / max(2.0, 1.0)
    if fade_per_cycle <= 0:
        return 500
    return max(0, int(remaining_capacity_pct / fade_per_cycle * 10))
