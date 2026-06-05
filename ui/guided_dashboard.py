"""Plain-language dashboard specs for non-technical users."""
from __future__ import annotations

from typing import Any

import tools
from adapters._dashboard import dashboard_spec, grade_badge_variant

GRADE_PLAIN = {
    "A": {
        "title": "Excellent — Ready for Second Life",
        "summary": "This battery still has strong capacity. It is a good candidate for home energy storage or mild reuse in a vehicle.",
        "next_step": "Update the material passport and deploy to a second-life application.",
        "badge": "success",
    },
    "B": {
        "title": "Good — Backup Power Use",
        "summary": "This battery has useful life left for low-stress roles like backup power or industrial buffering.",
        "next_step": "Pair with a material passport and plan a controlled second-life installation.",
        "badge": "default",
    },
    "C": {
        "title": "Fair — Limited Reuse",
        "summary": "Capacity is fading. Reuse is possible only after inspection and possible module refurbishment.",
        "next_step": "Inspect modules carefully before any redeployment.",
        "badge": "warning",
    },
    "R": {
        "title": "Recycle — Recover the Materials",
        "summary": "This battery has reached end-of-life for reuse. The best path is safe disassembly and material recovery.",
        "next_step": "Follow the disassembly plan to recover lithium, cobalt, nickel, and other valuable materials.",
        "badge": "destructive",
    },
}

BATTERY_CHOICES = {
    "1": ("synthetic_demo", "Sample Fleet Battery", "A typical retired EV pack from a delivery fleet."),
    "2": ("nasa_b0005", "Lab-Tested Battery", "Real-world aging data from a NASA research cell."),
}


def build_welcome_spec() -> dict[str, Any]:
    return dashboard_spec(
        "Welcome — Battery Sustainability Guide",
        [
            {
                "name": "Start Here",
                "widgets": [
                    {
                        "kind": "text",
                        "heading": "What does this tool do?",
                        "body": (
                            "This guide helps you decide what happens to a used vehicle battery — "
                            "whether it can power a home, serve as backup, or should be recycled. "
                            "You do not need any technical background."
                        ),
                        "level": "h2",
                    },
                    {
                        "kind": "checklist",
                        "title": "The journey in 6 simple steps",
                        "items": [
                            {"label": "Step 0 — Pick a battery photo (AI visual check)"},
                            {"label": "Step 1 — Check battery health"},
                            {"label": "Step 2 — Get a clear recommendation"},
                            {"label": "Step 3 — See what materials are inside"},
                            {"label": "Step 4 — Plan safe disassembly (if recycling)"},
                            {"label": "Step 5 — Understand the environmental benefit"},
                        ],
                    },
                    {
                        "kind": "text",
                        "heading": "How to use",
                        "body": "In the terminal, type 1 to start with a photo check, or pick another number from the menu.",
                    },
                ],
            }
        ],
    )


def build_photo_gallery_spec() -> dict[str, Any]:
    photos = tools.list_sample_photos()
    return dashboard_spec(
        "Step 0 — Pick a Battery Photo",
        [
            {
                "name": "Gallery",
                "widgets": [
                    {
                        "kind": "text",
                        "heading": "Which battery looks like yours?",
                        "body": "In the terminal below, type the number (1–4) that best matches the battery you want to check.",
                        "level": "h2",
                    },
                    {
                        "kind": "table",
                        "title": "Sample photos",
                        "columns": ["#", "Description"],
                        "rows": [[p["id"], p["label"]] for p in photos],
                    },
                    {
                        "kind": "text",
                        "heading": "What happens next?",
                        "body": "Our AI will look at the photo for swelling, damage, and corrosion — then guide you through the full battery journey.",
                    },
                ],
            }
        ],
    )


def build_vision_result_spec(photo: dict[str, Any], vision: dict[str, Any]) -> dict[str, Any]:
    safety_variant = {
        "low": "success",
        "medium": "warning",
        "high": "destructive",
    }.get(vision.get("safety_risk", "low"), "default")

    badges = [
        {"label": f"Safety: {vision.get('safety_risk', 'unknown').title()}", "variant": safety_variant},
    ]
    if vision.get("swelling_detected"):
        badges.append({"label": "Swelling detected", "variant": "destructive"})
    if vision.get("condition") == "healthy":
        badges.append({"label": "Looks healthy", "variant": "success"})

    widgets: list[dict] = [
        {
            "kind": "text",
            "heading": "What we saw",
            "body": vision.get("plain_summary", ""),
            "level": "h2",
        },
        {"kind": "badges", "items": badges},
    ]
    if photo.get("data_url"):
        widgets.insert(
            0,
            {
                "kind": "image",
                "title": photo.get("label", "Battery photo"),
                "src": photo["data_url"],
                "alt": photo.get("label", "Battery photo"),
                "width": "100%",
            },
        )
    widgets.append(
        {
            "kind": "checklist",
            "title": "Visual findings",
            "items": [{"label": f} for f in vision.get("findings", [])],
        }
    )
    widgets.append(
        {
            "kind": "stat",
            "label": "Recommended action",
            "value": vision.get("recommended_action", "inspect").replace("_", " ").title(),
            "sub": f"Confidence {int(vision.get('confidence', 0) * 100)}%",
        }
    )

    return dashboard_spec(
        f"Photo Check — {photo.get('label', 'Battery')}",
        [{"name": "Visual Inspection", "widgets": widgets}],
    )


def build_help_spec() -> dict[str, Any]:
    return dashboard_spec(
        "Help — What Everything Means",
        [
            {
                "name": "Glossary",
                "widgets": [
                    {
                        "kind": "text",
                        "heading": "Photo Check (Step 0)",
                        "body": "You pick a sample photo of a battery. AI looks for visible swelling, damage, and corrosion — then combines that with health data to recommend reuse or recycling.",
                    },
                    {
                        "kind": "text",
                        "heading": "Battery Health (%)",
                        "body": "How much usable capacity is left compared to when the battery was new. Above 80% is strong; below 60% usually means recycle.",
                    },
                    {
                        "kind": "text",
                        "heading": "Grade A / B / C / R",
                        "body": "A simple rating. A and B mean reuse is worthwhile. C means limited reuse. R means recycle and recover materials.",
                    },
                    {
                        "kind": "text",
                        "heading": "Material Passport",
                        "body": "A digital identity card for the battery listing what it is made of, where it came from, and its environmental footprint.",
                    },
                    {
                        "kind": "text",
                        "heading": "Disassembly Plan",
                        "body": "A step-by-step guide for safely taking the battery apart and recovering valuable materials like lithium and aluminum.",
                    },
                    {
                        "kind": "text",
                        "heading": "Recyclability Design",
                        "body": "A comparison of how easy different battery designs are to take apart and recycle. Bolted beats glued.",
                    },
                ],
            }
        ],
    )


def build_journey_spec(
    component_id: str = "synthetic_demo",
    vision: dict[str, Any] | None = None,
    lifecycle: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Full guided lifecycle in plain language."""
    if lifecycle is None:
        if vision and vision.get("photo_id"):
            routed = tools.route_with_photo(str(vision["photo_id"]))
            lifecycle = routed["lifecycle"]
            component_id = lifecycle.get("component_id", component_id)
        else:
            lifecycle = tools.route_component_tool(component_id)
    soh = lifecycle["soh"]
    grade = lifecycle["grade"]
    passport = lifecycle["passport"]
    carbon = lifecycle["carbon"]
    disassembly = lifecycle.get("disassembly")
    grade_key = grade.get("grade", "R")
    plain = GRADE_PLAIN.get(grade_key, GRADE_PLAIN["R"])
    routing_reason = lifecycle.get("routing_reason", "")
    vision_data = lifecycle.get("vision") or vision

    battery_label = next((lbl for _, (cid, lbl, _) in BATTERY_CHOICES.items() if cid == component_id), component_id)

    fade_points = []
    try:
        env = tools.fetch_component_data(component_id)
        series = env.get("series", [{}])[0].get("points", [])
        fade_points = [{"cycle": p["cycle"], "health": p.get("soh_pct", p.get("capacity_ah"))} for p in series[-50:]]
    except Exception:
        pass

    story_widgets: list[dict] = [
        {
            "kind": "text",
            "heading": f"We analysed: {battery_label}",
            "body": plain["summary"],
            "level": "h2",
        },
        {
            "kind": "badges",
            "items": [
                {"label": plain["title"], "variant": plain["badge"]},
                {"label": f"Health {soh['soh_pct']}%", "variant": "default"},
            ],
        },
    ]
    if vision_data:
        story_widgets.append(
            {
                "kind": "text",
                "heading": "What the photo showed",
                "body": vision_data.get("plain_summary", ""),
            }
        )
    if routing_reason:
        story_widgets.append(
            {
                "kind": "text",
                "heading": "Why we chose this path",
                "body": routing_reason,
            }
        )
    story_widgets.append(
        {
            "kind": "text",
            "heading": "What happens next?",
            "body": plain["next_step"],
        }
    )

    tabs = [
        {
            "name": "1. Your Story",
            "widgets": story_widgets,
        },
        {
            "name": "2. Battery Health",
            "widgets": [
                {"kind": "ring", "label": "Remaining Battery Health", "value": int(soh["soh_pct"])},
                {
                    "kind": "stat",
                    "label": "Confidence Range",
                    "value": f"{soh['soh_low']}% – {soh['soh_high']}%",
                    "sub": "Our estimate range",
                },
                {
                    "kind": "stat",
                    "label": "Charge Cycles Used",
                    "value": str(grade.get("effective_soh", soh["soh_pct"])),
                    "sub": f"Rated grade {grade_key}",
                },
                *(
                    [
                        {
                            "kind": "line",
                            "title": "How health declined over time",
                            "data": fade_points,
                            "x_key": "cycle",
                            "y_keys": ["health"],
                        }
                    ]
                    if fade_points
                    else []
                ),
                {
                    "kind": "text",
                    "heading": "In plain English",
                    "body": (
                        f"This battery has about {soh['soh_pct']}% of its original capacity left. "
                        f"{plain['summary']}"
                    ),
                },
            ],
        },
        {
            "name": "3. Recommendation",
            "widgets": [
                *(
                    [{"kind": "badges", "items": [{"label": "Inspection required", "variant": "warning"}]}]
                    if grade.get("inspect_required")
                    else []
                ),
                {
                    "kind": "stat",
                    "label": "Best Use",
                    "value": grade.get("second_life_use", "recycle").replace("_", " ").title(),
                    "sub": grade.get("recommendation", ""),
                },
                {
                    "kind": "stat",
                    "label": "Estimated Value",
                    "value": f"${grade.get('estimated_value_usd', 0)}",
                    "sub": "If routed to second life",
                },
                {
                    "kind": "badges",
                    "items": [{"label": f"Grade {grade_key}", "variant": grade_badge_variant(grade_key)}],
                },
                {"kind": "text", "heading": "Our recommendation", "body": grade.get("recommendation", ""), "level": "h2"},
                *(
                    [{"kind": "text", "heading": "Photo + data combined", "body": routing_reason}]
                    if routing_reason
                    else []
                ),
            ],
        },
        {
            "name": "4. Materials",
            "widgets": [
                {
                    "kind": "stat",
                    "label": "Carbon Footprint",
                    "value": f"{passport.get('carbon_footprint_kg', 0)} kg CO2e",
                    "sub": "From manufacturing",
                },
                {
                    "kind": "pie",
                    "title": "What is inside this battery?",
                    "data": [
                        {"name": m["element"], "value": m["mass_kg"]}
                        for m in passport.get("materials", [])
                    ],
                },
                {
                    "kind": "table",
                    "title": "Material breakdown",
                    "columns": ["Material", "Weight (kg)", "Share (%)"],
                    "rows": [
                        [m["element"], m["mass_kg"], m["mass_pct"]]
                        for m in passport.get("materials", [])
                    ],
                },
            ],
        },
    ]

    if disassembly:
        steps = disassembly.get("steps", [])
        yields = disassembly.get("yields", [])
        tabs.append(
            {
                "name": "5. Recycling Plan",
                "widgets": [
                    {
                        "kind": "stat",
                        "label": "Recovery Value",
                        "value": f"${disassembly.get('economic_score_usd', 0)}",
                        "sub": f"{len(steps)} safe steps",
                    },
                    {
                        "kind": "checklist",
                        "title": "Safe disassembly steps",
                        "items": [{"label": f"{s['step']}. {s['action']} (Tool: {s['tool']})"} for s in steps[:8]],
                    },
                    {
                        "kind": "bar",
                        "title": "Material recovery value",
                        "data": [{"x": y["material"], "y": y["value_usd"]} for y in yields],
                        "x_key": "x",
                        "y_keys": ["y"],
                    },
                ],
            }
        )
    else:
        tabs.append(
            {
                "name": "5. Second Life",
                "widgets": [
                    {
                        "kind": "text",
                        "heading": "No disassembly needed",
                        "body": "This battery is healthy enough for reuse. Focus on finding the right second-life application rather than recycling.",
                        "level": "h2",
                    }
                ],
            }
        )

    tabs.append(
        {
            "name": "6. Planet Impact",
            "widgets": [
                {
                    "kind": "stat",
                    "label": "Environmental Benefit",
                    "value": f"{carbon.get('net_benefit_kg_co2e', 0)} kg CO2e",
                    "sub": "Compared to making a new battery",
                },
                {
                    "kind": "progress_list",
                    "title": "Impact breakdown",
                    "items": [
                        {
                            "label": "Second-life savings",
                            "value": min(100, int(carbon.get("second_life_savings_kg_co2e", 0) / 2)),
                        },
                        {
                            "label": "Recycling recovery",
                            "value": min(100, int(carbon.get("recycling_recovery_kg_co2e", 0) / 2)),
                        },
                    ],
                },
                {
                    "kind": "text",
                    "heading": "Why this matters",
                    "body": (
                        "Reusing or recycling batteries avoids mining new materials and reduces "
                        "greenhouse gas emissions across the automotive supply chain."
                    ),
                },
            ],
        }
    )

    return dashboard_spec(f"Your Battery Journey — {battery_label}", tabs)


def build_simple_view(view: str) -> dict[str, Any]:
    """Map friendly view names to existing adapter dashboards with retitled headers."""
    mapping = {
        "passport": ("material_passport", "What Is Inside the Battery?"),
        "disassembly": ("disassembly", "How We Take It Apart Safely"),
        "design": ("recyclability_design", "Which Design Is Easier to Recycle?"),
    }
    if view not in mapping:
        raise ValueError(f"Unknown view {view}")
    component, title = mapping[view]
    spec = tools.get_dashboard_spec(component)
    spec["params"]["title"] = title
    return spec


def build_battery_health_spec(choice_key: str) -> dict[str, Any]:
    if choice_key not in BATTERY_CHOICES:
        raise ValueError(f"Unknown battery choice {choice_key}")
    component_id, label, description = BATTERY_CHOICES[choice_key]
    env = tools.fetch_component_data(component_id)
    meta = env.get("meta", {})
    grade = meta.get("grade", "?")
    plain = GRADE_PLAIN.get(grade, GRADE_PLAIN["R"])
    series = env.get("series", [{}])[0].get("points", [])
    line_data = [{"cycle": p["cycle"], "health": p.get("soh_pct", 0)} for p in series]

    return dashboard_spec(
        f"Battery Health — {label}",
        [
            {
                "name": "Results",
                "widgets": [
                    {"kind": "ring", "label": "Battery Health", "value": int(meta.get("soh_pct", 0))},
                    {"kind": "badges", "items": [{"label": plain["title"], "variant": plain["badge"]}]},
                    {
                        "kind": "text",
                        "heading": "About this battery",
                        "body": description,
                    },
                    {
                        "kind": "text",
                        "heading": "What this means for you",
                        "body": plain["summary"],
                    },
                    {
                        "kind": "line",
                        "title": "Health over time",
                        "data": line_data,
                        "x_key": "cycle",
                        "y_keys": ["health"],
                    },
                    {
                        "kind": "text",
                        "heading": "Recommended next step",
                        "body": plain["next_step"],
                    },
                ],
            }
        ],
    )
