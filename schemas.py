"""Shared Pydantic schemas for the automotive sustainability platform."""
from __future__ import annotations

from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class MaterialEntry(BaseModel):
    element: str
    mass_kg: float
    mass_pct: float
    hazard: bool = False


class ProvenanceRecord(BaseModel):
    stage: str
    location: str
    timestamp: str


class MaterialPassport(BaseModel):
    passport_id: str = Field(default_factory=lambda: str(uuid4()))
    component_type: str
    component_id: str
    materials: list[MaterialEntry] = []
    provenance: list[ProvenanceRecord] = []
    carbon_footprint_kg: float = 0.0
    recyclability_score: float = 0.0
    soh_grade: str | None = None
    soh_pct: float | None = None
    cycle_count: int | None = None
    second_life_route: str | None = None
    events: list[dict[str, Any]] = []


class DisassemblyStep(BaseModel):
    step: int
    action: str
    tool: str
    ppe: str = "safety glasses"
    hazard_level: str = "low"
    estimated_minutes: int = 5


class RecoveryYield(BaseModel):
    material: str
    mass_kg: float
    recovery_pct: float
    value_usd: float


class DisassemblyPlan(BaseModel):
    component_id: str
    steps: list[DisassemblyStep] = []
    yields: list[RecoveryYield] = []
    total_steps: int = 0
    economic_score_usd: float = 0.0


class DesignVariant(BaseModel):
    variant_id: str
    name: str
    description: str
    fasteners: int = 0
    adhesives: int = 0
    welded_joints: int = 0
    mono_material: bool = False
    mixed_polymers: int = 0
    recyclability_score: float = 0.0


class CarbonReport(BaseModel):
    manufacturing_kg_co2e: float = 0.0
    second_life_savings_kg_co2e: float = 0.0
    recycling_recovery_kg_co2e: float = 0.0
    net_benefit_kg_co2e: float = 0.0
    route: str = ""


class ComponentEnvelope(BaseModel):
    component: str
    resource: str
    entities: list[dict[str, Any]] = []
    series: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    meta: dict[str, Any] = {}


class VisualInspectionResult(BaseModel):
    photo_id: str = ""
    condition: str = "worn"  # healthy | worn | damaged | critical
    swelling_detected: bool = False
    corrosion_detected: bool = False
    casing_damage: bool = False
    safety_risk: str = "low"  # low | medium | high
    recommended_action: str = "inspect_further"  # second_life | inspect_further | recycle_immediately
    confidence: float = 0.0
    plain_summary: str = ""
    findings: list[str] = []
    source: str = "openai_vision"
