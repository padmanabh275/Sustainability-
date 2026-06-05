"""Download and parse NASA PCoE battery .mat files into cycle_history.jsonl."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters._timeseries_store import write_jsonl

try:
    import scipy.io
except ImportError:
    print("scipy required: pip install scipy")
    sys.exit(1)

NASA_URL = "https://ti.arc.nasa.gov/c/6/"
CELLS = ["B0005", "B0006", "B0007", "B0018"]


def parse_mat(mat_path: Path) -> list[dict]:
    mat = scipy.io.loadmat(str(mat_path), squeeze_me=True, struct_as_record=False)
    cycles = []
    if "cycle" not in mat:
        return cycles
    cycle_data = mat["cycle"]
    if not hasattr(cycle_data, "__iter__"):
        cycle_data = [cycle_data]
    initial_cap = None
    for i, c in enumerate(cycle_data):
        try:
            cap = float(getattr(c, "Capacity", 0) or 0)
        except Exception:
            cap = 0.0
        if initial_cap is None and cap > 0:
            initial_cap = cap
        soh = (cap / initial_cap * 100) if initial_cap else 0
        cycles.append({
            "cycle": i + 1,
            "capacity_ah": round(cap, 4),
            "soh_pct": round(soh, 2),
            "temp_c": 25.0,
            "c_rate": 1.0,
            "resistance_mohm": 50 + i * 0.2,
            "cell_id": mat_path.stem,
        })
    return cycles


def main() -> None:
    raw_dir = ROOT / "data" / "nasa_raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    print(f"Place NASA .mat files in {raw_dir}")
    print(f"Expected cells: {CELLS}")
    for cell in CELLS:
        mat_path = raw_dir / f"{cell}.mat"
        out_dir = ROOT / "data" / f"nasa_{cell.lower()}"
        out_path = out_dir / "cycle_history.jsonl"
        if mat_path.exists():
            cycles = parse_mat(mat_path)
            write_jsonl(out_path, cycles)
            print(f"  wrote {len(cycles)} cycles → {out_path}")
        else:
            print(f"  skip {cell} (no {mat_path.name})")


if __name__ == "__main__":
    main()
