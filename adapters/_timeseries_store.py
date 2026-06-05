"""JSONL cycle history helpers."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any


def generate_synthetic_cycles(
    *,
    cell_id: str = "demo",
    initial_capacity: float = 2.0,
    num_cycles: int = 170,
    fade_per_cycle: float = 0.004,
    seed: int = 42,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    cycles = []
    for i in range(1, num_cycles + 1):
        capacity = max(0.5, initial_capacity - fade_per_cycle * i + rng.uniform(-0.02, 0.02))
        soh = (capacity / initial_capacity) * 100
        cycles.append(
            {
                "cycle": i,
                "capacity_ah": round(capacity, 4),
                "soh_pct": round(soh, 2),
                "temp_c": round(25 + rng.uniform(0, 12) + (5 if i % 20 == 0 else 0), 1),
                "c_rate": round(1.0 + rng.uniform(0, 0.8), 2),
                "resistance_mohm": round(50 + i * 0.15 + rng.uniform(-2, 2), 2),
                "cell_id": cell_id,
            }
        )
    return cycles


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
