"""Auto-discover ComponentAdapter subclasses."""
from __future__ import annotations

import importlib
import inspect
import pkgutil
import sys
from pathlib import Path

from adapters.base import ComponentAdapter

_REGISTRY: dict[str, ComponentAdapter] = {}
_ALIASES: dict[str, str] = {
    "nasa": "nasa_b0005",
    "synthetic": "synthetic_demo",
    "passport": "material_passport",
    "disasm": "disassembly",
    "recyclability": "recyclability_design",
}


def _load() -> None:
    pkg_dir = Path(__file__).parent
    for mod in pkgutil.iter_modules([str(pkg_dir)]):
        if mod.name in {"base", "__init__"} or mod.name.startswith("_"):
            continue
        try:
            module = importlib.import_module(f"adapters.{mod.name}")
        except Exception as exc:
            print(f"[adapters] skipping {mod.name}: {exc}", file=sys.stderr)
            continue
        for _, obj in inspect.getmembers(module, inspect.isclass):
            if (
                obj is not ComponentAdapter
                and issubclass(obj, ComponentAdapter)
                and obj.__module__ == module.__name__
            ):
                try:
                    instance = obj()
                except Exception as exc:
                    print(
                        f"[adapters] cannot instantiate {obj.__name__}: {exc}",
                        file=sys.stderr,
                    )
                    continue
                if instance.name:
                    _REGISTRY[instance.name] = instance


_load()


def list_adapters() -> list[dict]:
    return sorted(
        (
            {
                "id": a.name,
                "label": a.label or a.name,
                "source": a.source_label or "",
                "default_resource": a.default_resource or "",
            }
            for a in _REGISTRY.values()
        ),
        key=lambda x: x["label"].lower(),
    )


def get(component: str) -> ComponentAdapter:
    if not component:
        raise KeyError("Empty component id.")
    key = _ALIASES.get(component.lower(), component.lower())
    if key not in _REGISTRY:
        raise KeyError(
            f"Unknown component {component!r}. Available: {sorted(_REGISTRY.keys())}"
        )
    return _REGISTRY[key]


def has(component: str) -> bool:
    if not component:
        return False
    key = _ALIASES.get(component.lower(), component.lower())
    return key in _REGISTRY
