"""PrefabApp builders for MCP app=True upload flow (Option C)."""
from __future__ import annotations

from prefab_ui.actions import SetState, ShowToast
from prefab_ui.actions.mcp import CallTool
from prefab_ui.app import PrefabApp
from prefab_ui.components import (
    Badge,
    Button,
    Card,
    CardContent,
    CardHeader,
    CardTitle,
    Column,
    DropZone,
    H2,
    H3,
    Image,
    Muted,
    Ring,
    Row,
    Select,
    SelectOption,
    Tab,
    Tabs,
    Text,
)
from prefab_ui.components.control_flow import Else, ForEach, If
from prefab_ui.rx import ERROR, RESULT, Rx

GRADE_BADGE = {"A": "success", "B": "default", "C": "warning", "R": "destructive"}
SAFETY_BADGE = {"low": "success", "medium": "warning", "high": "destructive"}


def _show_results() -> list:
    """After a successful tool call, store JSON and switch to results screen."""
    return [
        SetState("payload", RESULT),
        SetState("screen", "results"),
        ShowToast("Analysis complete", variant="success"),
    ]


def _analyze(tool: str, arguments: dict) -> CallTool:
    return CallTool(
        tool,
        arguments=arguments,
        on_success=_show_results(),
        on_error=ShowToast(ERROR, variant="error"),
    )


def build_battery_photo_app() -> PrefabApp:
    """Single-screen app: upload → results via client state (CallTool cannot swap PrefabApp views)."""
    with PrefabApp(
        state={"screen": "upload", "component_id": "synthetic_demo", "payload": None},
        css_class="max-w-4xl mx-auto p-6",
    ) as app:
        with If("screen == 'upload'"):
            with Card():
                with CardHeader():
                    CardTitle("Battery Photo Check")
                with CardContent():
                    with Column(gap=5):
                        Muted(
                            "Upload a photo of your battery pack. We will check for swelling, "
                            "damage, and corrosion, then show your full sustainability journey."
                        )
                        with Column(gap=1):
                            Muted("Health data profile (for charts & SOH)")
                            with Select(
                                name="component_id",
                                placeholder="Choose data profile...",
                                value="synthetic_demo",
                            ):
                                SelectOption(value="synthetic_demo", label="Sample fleet battery")
                                SelectOption(value="nasa_b0005", label="Lab-tested battery")
                        DropZone(
                            name="photo_files",
                            label="Drop your battery photo here",
                            description="JPG or PNG — click to browse",
                            accept="image/*",
                            multiple=False,
                            on_change=_analyze(
                                "process_battery_photo",
                                {
                                    "files": "{{ $event }}",
                                    "component_id": "{{ component_id }}",
                                },
                            ),
                        )
                        Muted("Or try a sample photo:")
                        with Row(gap=2):
                            Button(
                                "Healthy",
                                variant="outline",
                                on_click=_analyze(
                                    "process_sample_photo",
                                    {"photo_id": "1", "component_id": "{{ component_id }}"},
                                ),
                            )
                            Button(
                                "Worn",
                                variant="outline",
                                on_click=_analyze(
                                    "process_sample_photo",
                                    {"photo_id": "2", "component_id": "{{ component_id }}"},
                                ),
                            )
                            Button(
                                "Damaged",
                                variant="outline",
                                on_click=_analyze(
                                    "process_sample_photo",
                                    {"photo_id": "3", "component_id": "{{ component_id }}"},
                                ),
                            )
                            Button(
                                "Swollen",
                                variant="outline",
                                on_click=_analyze(
                                    "process_sample_photo",
                                    {"photo_id": "4", "component_id": "{{ component_id }}"},
                                ),
                            )

        with If("screen == 'results'"):
            with Card():
                with CardHeader():
                    CardTitle("Battery Analysis Results")
                with CardContent():
                    with Tabs(value="inspection"):
                        with Tab("Photo Check", value="inspection"):
                            with Column(gap=4):
                                Image(
                                    src="{{ payload.photo.data_url }}",
                                    alt="{{ payload.photo.label }}",
                                    width="100%",
                                )
                                H2("What we saw")
                                Text("{{ payload.vision.plain_summary }}")
                                with Row(gap=2):
                                    Badge(
                                        "Safety: {{ payload.vision.safety_risk }}",
                                        variant="default",
                                    )
                                    with If("payload.vision.swelling_detected"):
                                        Badge("Swelling detected", variant="destructive")
                                with ForEach("payload.vision.findings") as finding:
                                    Text(f"• {finding}")
                                with If("payload.lifecycle.routing_reason"):
                                    with Column(gap=1):
                                        H3("Why this path")
                                        Muted("{{ payload.lifecycle.routing_reason }}")
                        with Tab("Health & Grade", value="health"):
                            with Column(gap=4):
                                with Row(gap=6):
                                    with Column(gap=2):
                                        Muted("Battery Health")
                                        Ring(
                                            value=Rx("payload.lifecycle.soh.soh_pct"),
                                            label="{{ payload.lifecycle.soh.soh_pct }}%",
                                        )
                                    with Column(gap=1):
                                        Muted("Grade")
                                        H2("{{ payload.lifecycle.grade.grade }}")
                                        Badge(
                                            "{{ payload.lifecycle.grade.second_life_use }}",
                                            variant="default",
                                        )
                                Text("{{ payload.lifecycle.grade.recommendation }}")
                                Muted(
                                    "Confidence: {{ payload.lifecycle.soh.soh_low }}% – "
                                    "{{ payload.lifecycle.soh.soh_high }}%"
                                )
                        with Tab("Materials", value="materials"):
                            with Column(gap=3):
                                Muted(
                                    "Carbon footprint: "
                                    "{{ payload.lifecycle.passport.carbon_footprint_kg }} kg CO2e"
                                )
                                with ForEach("payload.lifecycle.passport.materials") as mat:
                                    Text(f"{mat.element}: {mat.mass_kg} kg ({mat.mass_pct}%)")
                        with Tab("Next Steps", value="next"):
                            with Column(gap=3):
                                with If("payload.lifecycle.disassembly"):
                                    H3("Recycling plan")
                                    Muted(
                                        "{{ payload.lifecycle.disassembly.total_steps }} steps · "
                                        "Recovery value "
                                        "${{ payload.lifecycle.disassembly.economic_score_usd }}"
                                    )
                                    with ForEach("payload.lifecycle.disassembly.steps") as step:
                                        Text(f"{step.step}. {step.action}")
                                with Else():
                                    H3("Second life")
                                    Muted(
                                        "No disassembly needed — this pack is a candidate for reuse."
                                    )
                                Muted(
                                    "Environmental benefit: "
                                    "{{ payload.lifecycle.carbon.net_benefit_kg_co2e }} kg CO2e"
                                )
                                Button(
                                    "Check another battery",
                                    variant="outline",
                                    on_click=[
                                        SetState("screen", "upload"),
                                        SetState("payload", None),
                                    ],
                                )
    return app


def build_upload_app() -> PrefabApp:
    """Alias for the unified battery photo app."""
    return build_battery_photo_app()
