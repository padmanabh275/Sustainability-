"""Sustainability talk-to-app UI — EAG Lesson D with real component data."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from env_loader import load_project_env

load_project_env()

import tools
from ui.dashboard_builder import (
    GENERATED,
    PrefabServer,
    restore_backup,
    save_backup,
    tail_log,
    write_app,
)

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
HERE = Path(__file__).parent
client = OpenAI()

SHOW_ALIASES = {
    "synthetic": "synthetic_demo",
    "nasa": "nasa_b0005",
    "passport": "material_passport",
    "disasm": "disassembly",
    "disassembly": "disassembly",
    "design": "recyclability_design",
    "recyclability": "recyclability_design",
    "ecosystem": "ecosystem",
}

PLANNER_PROMPT = """You design automotive sustainability dashboards (battery SOH, material passports,
disassembly, recyclability). Use the REAL DATA below — do not invent SOH numbers.

Template: {{"template": "dashboard", "params": {{"title": "...", "tabs": [{{"name": "...", "widgets": [...]}}]}}}}

Widget kinds: stat, badges, checklist, progress_list, ring, pie, bar, line, sparkline, table, text.

REAL DATA (ground truth):
{real_data}

Current spec: {current_spec}
User request: {user_request}

Respond with ONE JSON object only."""


def resolve_show_command(prompt: str) -> str | None:
    p = prompt.strip().lower()
    if p.startswith("show "):
        return SHOW_ALIASES.get(p[5:].strip(), p[5:].strip())
    if p in SHOW_ALIASES:
        return SHOW_ALIASES[p]
    return None


def deterministic_spec(component: str) -> dict:
    return tools.get_dashboard_spec(component)


def plan(user_request: str, current_spec: dict | None, real_data: dict | None = None) -> dict:
    prompt = PLANNER_PROMPT.format(
        real_data=json.dumps(real_data or {}, default=str)[:8000],
        current_spec=json.dumps(current_spec) if current_spec else "null",
        user_request=user_request,
    )
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "Reply with a single JSON object only."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
    )
    raw = (response.choices[0].message.content or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`").split("\n", 1)[1].rsplit("\n", 1)[0]
    return json.loads(raw)


def main() -> None:
    print("Sustainability Talk-to-App")
    print("Shortcuts: show nasa_b0005 | show synthetic_demo | show material_passport")
    print("           show disassembly | show recyclability_design | show ecosystem")
    print("Or describe changes in natural language. Type 'quit' to exit.\n")

    GENERATED.write_text(
        'from prefab_ui.app import PrefabApp\nfrom prefab_ui.components import Card, CardContent, CardHeader, CardTitle, Muted\n\n'
        'with PrefabApp(css_class="max-w-md mx-auto p-6") as app:\n'
        "    with Card():\n        with CardHeader():\n            CardTitle('Sustainability Platform')\n"
        "        with CardContent():\n            Muted('Type show ecosystem or show nasa_b0005...')\n",
        encoding="utf-8",
    )

    log_path = HERE / "prefab_server.log"
    log_path.write_text("")
    server = PrefabServer(GENERATED, log_path)
    print("Starting Prefab at http://127.0.0.1:5175 ...")
    server.start()
    time.sleep(1.5)

    current_spec: dict | None = None
    try:
        while True:
            user_input = input("\nWhat do you want to see (or change)? ").strip()
            if not user_input or user_input.lower() in {"quit", "exit"}:
                break
            if user_input.lower() == "list":
                for c in tools.list_components():
                    print(f"  {c['id']:25} {c['label']}")
                continue

            try:
                component = resolve_show_command(user_input)
                if component:
                    spec = deterministic_spec(component)
                    real_data = tools.fetch_component_data(component)
                    print(f"  deterministic: {component}")
                else:
                    real_data = tools.fetch_component_data("synthetic_demo")
                    spec = plan(user_input, current_spec, real_data=real_data)
                    print(f"  llm plan: {json.dumps(spec)[:200]}...")

                save_backup()
                write_app(spec)
                server.restart()
                time.sleep(1.5)
                log_tail = tail_log(log_path, 30)
                broken = (
                    (server._proc and server._proc.poll() is not None)
                    or "traceback" in log_tail.lower()
                )
                if broken:
                    print("  ✗ Prefab error — reverting")
                    print(log_tail)
                    if restore_backup():
                        server.restart()
                else:
                    current_spec = spec
                    print("  (browser reconnecting...)")
            except Exception as e:
                print(f"  error: {e}")
    except KeyboardInterrupt:
        pass
    finally:
        server.stop()


if __name__ == "__main__":
    main()
