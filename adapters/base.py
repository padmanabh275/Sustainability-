"""Component adapter contract for automotive sustainability domains."""
from __future__ import annotations

from typing import Any


class ComponentAdapter:
    name: str = ""
    label: str = ""
    source_label: str = ""
    default_resource: str = ""

    def fetch(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        raise NotImplementedError

    def normalise(self, raw: dict[str, Any], resource: str) -> dict[str, Any]:
        raise NotImplementedError

    def default_dashboard(self, data: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    def envelope(
        self,
        resource: str,
        *,
        entities: list[dict] | None = None,
        series: list[dict] | None = None,
        events: list[dict] | None = None,
        meta: dict | None = None,
    ) -> dict[str, Any]:
        return {
            "component": self.name,
            "resource": resource,
            "entities": entities or [],
            "series": series or [],
            "events": events or [],
            "meta": meta or {},
        }
