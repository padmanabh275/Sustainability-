"""Generate PowerPoint deck from present.md outline."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = ROOT.parent
IMAGES = ROOT / "data" / "sample_images"
OUTPUT = WORKSPACE / "AI_Sustainability_Platform.pptx"

# Theme
DARK = RGBColor(0x1A, 0x33, 0x29)
ACCENT = RGBColor(0x2E, 0x7D, 0x5A)
LIGHT = RGBColor(0xF4, 0xF7, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x5A, 0x6B, 0x63)


def _set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_title_bar(slide, title: str, subtitle: str | None = None) -> None:
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1.1))  # rectangle
    bar.fill.solid()
    bar.fill.fore_color.rgb = DARK
    bar.line.fill.background()
    tf = bar.text_frame
    tf.text = title
    p = tf.paragraphs[0]
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE
    if subtitle:
        sub = slide.shapes.add_textbox(Inches(0.5), Inches(1.15), Inches(9), Inches(0.4))
        stf = sub.text_frame
        stf.text = subtitle
        stf.paragraphs[0].font.size = Pt(14)
        stf.paragraphs[0].font.color.rgb = MUTED


def _add_bullets(slide, items: list[str], top: float = 1.6, left: float = 0.6, width: float = 8.8) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(5))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(18)
        p.font.color.rgb = DARK
        p.space_after = Pt(10)


def _add_notes(slide, text: str) -> None:
    if text.strip():
        slide.notes_slide.notes_text_frame.text = text.strip()


def _add_table(slide, headers: list[str], rows: list[list[str]], top: float, col_widths: list[float]) -> None:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table = slide.shapes.add_table(n_rows, n_cols, Inches(0.5), Inches(top), Inches(9), Inches(0.35 * n_rows)).table
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)
    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = ACCENT
        for p in cell.text_frame.paragraphs:
            p.font.bold = True
            p.font.size = Pt(11)
            p.font.color.rgb = WHITE
    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            cell = table.cell(r, c)
            cell.text = val
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(11)
                p.font.color.rgb = DARK


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    today = date.today().strftime("%d %b %Y")

    # --- Slide 1: Title ---
    s1 = prs.slides.add_slide(blank)
    _set_slide_bg(s1, LIGHT)
    title_box = s1.shapes.add_textbox(Inches(0.6), Inches(0.8), Inches(5.5), Inches(2))
    ttf = title_box.text_frame
    ttf.text = "AI-Driven Automotive\nSustainability Platform"
    ttf.paragraphs[0].font.size = Pt(36)
    ttf.paragraphs[0].font.bold = True
    ttf.paragraphs[0].font.color.rgb = DARK
    sub = ttf.add_paragraph()
    sub.text = "From battery photo to second-life or recycle — in one journey"
    sub.font.size = Pt(18)
    sub.font.color.rgb = ACCENT
    foot = s1.shapes.add_textbox(Inches(0.6), Inches(6.8), Inches(5), Inches(0.4))
    foot.text_frame.text = f"Sustainability / mcp-sustainability  ·  {today}"
    foot.text_frame.paragraphs[0].font.size = Pt(11)
    foot.text_frame.paragraphs[0].font.color.rgb = MUTED
    img1 = IMAGES / "photo_1_healthy.jpg"
    if img1.exists():
        s1.shapes.add_picture(str(img1), Inches(6.2), Inches(1.2), width=Inches(3.2))
    _add_notes(s1, "We built a platform that helps decide whether a used EV battery should get a second life or go straight to safe recycling.")

    # --- Slide 2: Problem ---
    s2 = prs.slides.add_slide(blank)
    _set_slide_bg(s2, WHITE)
    _add_title_bar(s2, "The Problem")
    _add_bullets(s2, [
        "Millions of EV batteries reaching end-of-first-life — wrong routing wastes materials or creates safety risk",
        "Operators lack a single view: visual condition + health data + materials + carbon impact",
        "Regulators push Digital Product Passports (DPP) and traceable recovery",
    ])
    guess = s2.shapes.add_textbox(Inches(0.6), Inches(4.2), Inches(4), Inches(1.2))
    guess.text_frame.text = "Before: Guesswork\nAfter: Data + vision + passport"
    for p in guess.text_frame.paragraphs:
        p.font.size = Pt(16)
        p.font.color.rgb = ACCENT
    _add_notes(s2, "Emphasize swollen packs must never enter second life.")

    # --- Slide 3: Solution ---
    s3 = prs.slides.add_slide(blank)
    _set_slide_bg(s3, LIGHT)
    _add_title_bar(s3, "Our Solution")
    sol = s3.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(8.8), Inches(2.5))
    stf = sol.text_frame
    stf.word_wrap = True
    stf.text = (
        "An MCP-powered sustainability platform that merges AI photo inspection, "
        "SOH prediction, material passports, and recyclability scoring into one actionable journey."
    )
    stf.paragraphs[0].font.size = Pt(22)
    stf.paragraphs[0].font.italic = True
    stf.paragraphs[0].font.color.rgb = DARK
    arch = s3.shapes.add_textbox(Inches(0.6), Inches(4.5), Inches(8.8), Inches(2))
    atf = arch.text_frame
    atf.text = "Four entry points → one core pipeline (tools.py + models/)"
    p2 = atf.add_paragraph()
    p2.text = "Option C browser  ·  Guided UI  ·  Power UI  ·  Cursor MCP agents"
    for p in atf.paragraphs:
        p.font.size = Pt(16)
        p.font.color.rgb = MUTED
    _add_notes(s3, "One pipeline with multiple front doors.")

    # --- Slide 4: Four pillars ---
    s4 = prs.slides.add_slide(blank)
    _set_slide_bg(s4, WHITE)
    _add_title_bar(s4, "Four Focus Areas")
    _add_table(
        s4,
        ["Pillar", "What we built", "Demo touchpoint"],
        [
            ["Second-life grading", "SOH % from cycle data", "Health & Grade tab"],
            ["Disassembly & recovery", "Step-by-step plan + economic score", "Next Steps tab (Grade R)"],
            ["Material passports", "BOM → DPP-aligned passport", "Materials tab"],
            ["Design for recyclability", "Variant scoring + AI suggestions", "Guided menu option 8"],
        ],
        top=1.5,
        col_widths=[2.2, 3.5, 3.3],
    )
    _add_notes(s4, "Map each pillar to a live demo tab.")

    # --- Slide 5: Architecture ---
    s5 = prs.slides.add_slide(blank)
    _set_slide_bg(s5, LIGHT)
    _add_title_bar(s5, "System Architecture")
    _add_bullets(s5, [
        "Clients: Option C browser · Guided UI · Power UI · Cursor IDE",
        "MCP layer: FastMCP server + BatteryPhotoCheck app",
        "Shared core: tools.py · models/ · adapters/ · data/",
        "External: OpenAI Vision · NASA PCoE data (optional)",
        "One brain — four UIs, same lifecycle logic",
    ], top=1.5)
    _add_notes(s5, "We didn't build four separate apps — we built one pipeline with multiple front doors.")

    # --- Slide 6: Lifecycle ---
    s6 = prs.slides.add_slide(blank)
    _set_slide_bg(s6, WHITE)
    _add_title_bar(s6, "Lifecycle Pipeline")
    flow = s6.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(8.8), Inches(1))
    flow.text_frame.text = "Photo (optional) + Cycle history → Vision → SOH → Grade merge → Passport · Disassembly · Carbon"
    flow.text_frame.paragraphs[0].font.size = Pt(16)
    flow.text_frame.paragraphs[0].font.color.rgb = DARK
    _add_bullets(s6, [
        "Photos detect visible risk (swelling, corrosion, casing damage)",
        "Cycle data drives SOH % — never guessed from a picture alone",
        "Vision can override grade at merge point (_apply_vision_to_grade)",
        "Grade R triggers disassembly plan and material recovery path",
    ], top=2.3)
    key = s6.shapes.add_textbox(Inches(0.6), Inches(5.5), Inches(8.5), Inches(0.8))
    key.text_frame.text = "Key: Safety-first — swollen packs force Grade R regardless of SOH curve"
    key.text_frame.paragraphs[0].font.bold = True
    key.text_frame.paragraphs[0].font.size = Pt(16)
    key.text_frame.paragraphs[0].font.color.rgb = ACCENT
    _add_notes(s6, "Walk left-to-right on the pipeline diagram if you exported from README.")

    # --- Slide 7: Vision ---
    s7 = prs.slides.add_slide(blank)
    _set_slide_bg(s7, LIGHT)
    _add_title_bar(s7, "Step 0 — AI Vision Inspection")
    _add_bullets(s7, [
        "Checks: swelling · corrosion · casing damage · safety risk",
        "Outputs plain-language summary for operators",
    ], top=1.4, width=4.5)
    _add_table(
        s7,
        ["ID", "Label", "Routing"],
        [
            ["1", "Healthy", "Second-life friendly"],
            ["2", "Worn", "Inspect further"],
            ["3", "Damaged", "Downgrade / inspect"],
            ["4", "Swollen", "Grade R — recycle immediately"],
        ],
        top=3.0,
        col_widths=[0.6, 2.5, 3.5],
    )
    for name, left in [("photo_1_healthy.jpg", 6.0), ("photo_4_swollen.jpg", 7.6)]:
        p = IMAGES / name
        if p.exists():
            s7.shapes.add_picture(str(p), Inches(left), Inches(1.3), width=Inches(1.4))
    _add_notes(s7, "Photo 4 is the dramatic demo — use Swollen button live.")

    # --- Slide 8: Grading ---
    s8 = prs.slides.add_slide(blank)
    _set_slide_bg(s8, WHITE)
    _add_title_bar(s8, "Grading & Routing")
    _add_table(
        s8,
        ["Grade", "Meaning", "Typical path"],
        [
            ["A", "High SOH", "Premium second life"],
            ["B", "Good", "Standard reuse"],
            ["C", "Marginal", "Limited second life"],
            ["R", "End of reuse", "Disassembly + material recovery"],
        ],
        top=1.5,
        col_widths=[1.0, 2.5, 5.5],
    )
    note = s8.shapes.add_textbox(Inches(0.6), Inches(4.5), Inches(8.5), Inches(1))
    note.text_frame.text = "Demo: Swollen photo → Grade R at ~62% SOH (vision override)"
    note.text_frame.paragraphs[0].font.size = Pt(16)
    note.text_frame.paragraphs[0].font.color.rgb = ACCENT
    _add_notes(s8, "Vision forces R when swelling is detected, regardless of SOH curve.")

    # --- Slide 9: Passport ---
    s9 = prs.slides.add_slide(blank)
    _set_slide_bg(s9, LIGHT)
    _add_title_bar(s9, "Material Passport & Recovery")
    _add_bullets(s9, [
        "Passport lists elements, mass %, carbon footprint (EV battery BOM)",
        "Grade R triggers disassembly plan — steps, recovery value, yields",
        "Carbon report: net benefit of recycle vs landfill",
        "DPP-aligned structure for regulatory traceability",
    ])
    _add_notes(s9, "Show Materials and Next Steps tabs from Swollen demo run.")

    # --- Slide 10: Design ---
    s10 = prs.slides.add_slide(blank)
    _set_slide_bg(s10, WHITE)
    _add_title_bar(s10, "Design for Recyclability")
    _add_bullets(s10, [
        "Three design variants (design_a, design_b, design_c) scored for teardown ease",
        "suggest_design_improvements — generative hints (modular clips, fewer adhesives)",
        "Ties to EU circular-design and end-of-life planning narrative",
    ])
    _add_notes(s10, "Brief — skip if short on time; covered in pillar 4.")

    # --- Slide 11: Demo ---
    s11 = prs.slides.add_slide(blank)
    _set_slide_bg(s11, DARK)
    demo_title = s11.shapes.add_textbox(Inches(0.6), Inches(0.5), Inches(9), Inches(0.8))
    demo_title.text_frame.text = "Live Demo — Option C"
    demo_title.text_frame.paragraphs[0].font.size = Pt(32)
    demo_title.text_frame.paragraphs[0].font.bold = True
    demo_title.text_frame.paragraphs[0].font.color.rgb = WHITE
    steps = [
        "1. python run_mcp_app.py  →  http://localhost:8080",
        "2. Launch battery_upload_app",
        "3. Pick fleet or lab battery profile (SOH data)",
        "4. Click SWOLLEN (or drop a real photo)",
        "5. Walk tabs: Photo Check → Health & Grade → Materials → Next Steps",
        "Backup: python ui/guided_flow.py → menu 1 → photo 4",
    ]
    box = s11.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(8.8), Inches(5))
    tf = box.text_frame
    for i, step in enumerate(steps):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = step
        p.font.size = Pt(20)
        p.font.color.rgb = WHITE
        p.space_after = Pt(12)
    _add_notes(s11, "Vision call is live to OpenAI — typically 3–8 seconds. Hard-refresh browser if buttons seem stuck.")

    # --- Slide 12: Tech stack ---
    s12 = prs.slides.add_slide(blank)
    _set_slide_bg(s12, WHITE)
    _add_title_bar(s12, "Tech Stack")
    _add_table(
        s12,
        ["Layer", "Technology"],
        [
            ["Runtime", "Python 3.12, torch_env"],
            ["MCP", "FastMCP 3.x, server.py"],
            ["Browser UI", "Prefab UI, FastMCP Apps (run_mcp_app.py)"],
            ["Vision", "OpenAI gpt-4o"],
            ["ML / rules", "scikit-learn SOH, grading rules, NASA proxy curves"],
            ["Data", "JSON/JSONL, sample BOM, 4 demo photos"],
            ["Agent IDE", "Cursor MCP stdio"],
        ],
        top=1.5,
        col_widths=[2.5, 6.5],
    )

    # --- Slide 13: Limitations ---
    s13 = prs.slides.add_slide(blank)
    _set_slide_bg(s13, LIGHT)
    _add_title_bar(s13, "Results & Limitations")
    shipped = s13.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(4.3), Inches(4.5))
    stf = shipped.text_frame
    stf.text = "Shipped today"
    stf.paragraphs[0].font.bold = True
    stf.paragraphs[0].font.size = Pt(18)
    stf.paragraphs[0].font.color.rgb = ACCENT
    for item in [
        "End-to-end photo → grade → passport → disassembly → carbon",
        "Four UIs sharing one tools.py core",
        "MCP tools for agent automation",
    ]:
        p = stf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK
    limits = s13.shapes.add_textbox(Inches(5.2), Inches(1.5), Inches(4.3), Inches(4.5))
    ltf = limits.text_frame
    ltf.text = "Limitations"
    ltf.paragraphs[0].font.bold = True
    ltf.paragraphs[0].font.size = Pt(18)
    ltf.paragraphs[0].font.color.rgb = RGBColor(0xB3, 0x5C, 0x3C)
    for item in [
        "SOH from demo cycle data, not live BMS",
        "Vision = visible condition only",
        "NASA adapter uses proxy unless .mat loaded",
        "Single-pack BOM sample",
    ]:
        p = ltf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK

    # --- Slide 14: Close ---
    s14 = prs.slides.add_slide(blank)
    _set_slide_bg(s14, DARK)
    close = s14.shapes.add_textbox(Inches(0.6), Inches(1.2), Inches(8.8), Inches(2))
    ctf = close.text_frame
    ctf.word_wrap = True
    ctf.text = (
        "One photo, one health profile, one clear path — reuse or recycle — "
        "with the materials and carbon impact to back it up."
    )
    ctf.paragraphs[0].font.size = Pt(24)
    ctf.paragraphs[0].font.italic = True
    ctf.paragraphs[0].font.color.rgb = WHITE
    road = s14.shapes.add_textbox(Inches(0.6), Inches(3.8), Inches(8.8), Inches(2.5))
    rtf = road.text_frame
    rtf.text = "Next steps"
    rtf.paragraphs[0].font.bold = True
    rtf.paragraphs[0].font.size = Pt(18)
    rtf.paragraphs[0].font.color.rgb = ACCENT
    for item in [
        "Live BMS / fleet telemetry ingestion",
        "Multi-pack batch grading dashboard",
        "Regulatory DPP export (EU battery regulation)",
        "On-device vision for air-gapped workshops",
    ]:
        p = rtf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(16)
        p.font.color.rgb = WHITE
    thanks = s14.shapes.add_textbox(Inches(0.6), Inches(6.5), Inches(5), Inches(0.5))
    thanks.text_frame.text = "Thank you — Questions?"
    thanks.text_frame.paragraphs[0].font.size = Pt(22)
    thanks.text_frame.paragraphs[0].font.color.rgb = WHITE

    # --- Appendix: Q&A ---
    s15 = prs.slides.add_slide(blank)
    _set_slide_bg(s15, WHITE)
    _add_title_bar(s15, "Appendix — Q&A")
    _add_table(
        s15,
        ["Question", "Answer"],
        [
            ["Can you tell SOH from a photo?", "No — photo = safety; SOH = cycle history"],
            ["What if vision is wrong?", "Operator override; inspect_further flag"],
            ["Production-ready?", "Prototype; core pipeline real, data is sample/proxy"],
            ["Why MCP?", "Same tools for UI, browser, and Cursor agents"],
            ["EU battery regulation?", "DPP-aligned passport; export on roadmap"],
        ],
        top=1.5,
        col_widths=[4.0, 5.0],
    )

    prs.save(str(OUTPUT))
    return OUTPUT


if __name__ == "__main__":
    path = build()
    print(f"Saved: {path}")
