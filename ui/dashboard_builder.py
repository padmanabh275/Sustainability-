"""EAG talk-to-app dashboard spec → Prefab Python renderer."""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).parent
GENERATED = HERE / "generated_app.py"


def _slug(s: str, default: str = "k") -> str:
    out = re.sub(r"[^a-zA-Z0-9_]+", "_", str(s)).strip("_").lower()
    return out or default


def widget_lines(w: dict, ctx: dict) -> list[str]:
    kind = w.get("kind", "")
    ctx["uid"] = ctx.get("uid", 0) + 1
    uid = ctx["uid"]

    if kind == "stat":
        label, value, sub = w.get("label", ""), str(w.get("value", "")), w.get("sub", "")
        out = ["with Column(gap=1):", f"    Muted({label!r})", f"    H1({value!r})"]
        if sub:
            out.append(f"    Muted({sub!r})")
        return out

    if kind == "badges":
        out = ["with Row(gap=2):"]
        for it in w.get("items", []):
            lbl = it.get("label", "") if isinstance(it, dict) else str(it)
            var = it.get("variant", "default") if isinstance(it, dict) else "default"
            out.append(f"    Badge({lbl!r}, variant={var!r})")
        return out or ['Muted("(no badges)")']

    if kind == "checklist":
        items, title = w.get("items", []), w.get("title")
        out: list[str] = []
        if title:
            out.append(f"H3({title!r})")
        out.append("with Column(gap=2):")
        for i, it in enumerate(items):
            label = it.get("label", f"Item {i+1}") if isinstance(it, dict) else str(it)
            out += ["    with Row(gap=3):", f'        Checkbox(name="cb_{uid}_{i}")', f"        Text({label!r})"]
        return out

    if kind == "progress_list":
        items, title = w.get("items", []), w.get("title")
        out: list[str] = []
        if title:
            out.append(f"H3({title!r})")
        out.append("with Column(gap=3):")
        for it in items:
            if not isinstance(it, dict):
                continue
            val = max(0, min(100, int(it.get("value", 0))))
            out += ["    with Column(gap=1):", f"        Text({it.get('label', '')!r})", f"        Progress(value={val})"]
        return out

    if kind == "ring":
        value = max(0, min(100, int(w.get("value", 0))))
        suffix = w.get("suffix", "%")
        out = ["with Column(gap=2):"]
        if w.get("label"):
            out.append(f"    H3({w['label']!r})")
        out.append(f'    Ring(value={value}, label="{value}{suffix}")')
        return out

    if kind == "pie":
        data = w.get("data", [])
        name_key, value_key = w.get("name_key", "name"), w.get("value_key", "value")
        clean = [{name_key: r[name_key], value_key: r[value_key]} for r in data if isinstance(r, dict)]
        out = ["with Column(gap=2):"]
        if w.get("title"):
            out.append(f"    H3({w['title']!r})")
        out.append(f"    PieChart(data={clean!r}, data_key={value_key!r}, name_key={name_key!r}, show_legend=True)")
        return out

    if kind in ("bar", "line"):
        data, x_key = w.get("data", []), w.get("x_key", "x")
        y_keys = w.get("y_keys", ["y"])
        if isinstance(y_keys, str):
            y_keys = [y_keys]
        series = ", ".join(f"ChartSeries(data_key={yk!r}, label={yk!r})" for yk in y_keys)
        chart = "BarChart" if kind == "bar" else "LineChart"
        out = ["with Column(gap=2):"]
        if w.get("title"):
            out.append(f"    H3({w['title']!r})")
        out += [
            f"    {chart}(data={data!r}, series=[{series}], x_axis={x_key!r}, show_legend={len(y_keys) > 1})"
        ]
        return out

    if kind == "sparkline":
        out = ["with Column(gap=2):"]
        if w.get("title"):
            out.append(f"    H3({w['title']!r})")
        out.append(f"    Sparkline(data={w.get('values', [])!r})")
        return out

    if kind == "table":
        columns, rows = w.get("columns", []), w.get("rows", [])
        out = ["with Column(gap=2):"]
        if w.get("title"):
            out.append(f"    H3({w['title']!r})")
        out.append("    with Row(gap=3):")
        for col in columns:
            out.append(f"        Text({str(col)!r})")
        for row in rows:
            out.append("    with Row(gap=3):")
            cells = row if isinstance(row, list) else [row.get(c, "") for c in columns]
            for cell in cells:
                out.append(f"        Text({str(cell)!r})")
        return out

    if kind == "text":
        out = ["with Column(gap=1):"]
        heading, level = w.get("heading", ""), str(w.get("level", "h3")).lower()
        if heading:
            tag = {"h1": "H1", "h2": "H2"}.get(level, "H3")
            out.append(f"    {tag}({heading!r})")
        if w.get("body"):
            out.append(f"    Muted({w['body']!r})")
        return out

    if kind == "image":
        src = w.get("src", "")
        alt = w.get("alt", "Battery photo")
        width = w.get("width", "100%")
        out = ["with Column(gap=2):"]
        if w.get("title"):
            out.append(f"    H3({w['title']!r})")
        out.append(f"    Image(src={src!r}, alt={alt!r}, width={width!r})")
        return out

    return [f'Muted("Unknown widget: {kind}")']


def dashboard(title: str, tabs: list[dict]) -> str:
    if not tabs:
        tabs = [{"name": "Main", "widgets": [{"kind": "text", "heading": "Empty dashboard"}]}]
    ctx: dict = {"uid": 0}
    TAB_INDENT = " " * 24
    built_tabs: list[tuple[str, str, str]] = []
    for i, tab in enumerate(tabs):
        name = str(tab.get("name") or f"Tab {i+1}")
        value = _slug(tab.get("value") or name, f"tab_{i+1}")
        body_lines: list[str] = []
        for w in tab.get("widgets") or []:
            for line in widget_lines(w, ctx):
                body_lines.append((TAB_INDENT + line) if line else "")
        if not body_lines:
            body_lines = [TAB_INDENT + 'Muted("(empty tab)")']
        built_tabs.append((name, value, "\n".join(body_lines)))

    parts = [
        "from prefab_ui.app import PrefabApp",
        "from prefab_ui.components import (",
        "    Badge, Card, CardContent, CardHeader, CardTitle, Checkbox, Column,",
        "    H1, H2, H3, Image, Muted, Progress, Ring, Row, Tab, Tabs, Text,",
        ")",
        "from prefab_ui.components.charts import BarChart, ChartSeries, LineChart, PieChart, Sparkline",
        "",
        'with PrefabApp(css_class="max-w-5xl mx-auto p-6") as app:',
        "    with Card():",
        "        with CardHeader():",
        f"            CardTitle({title!r})",
        "        with CardContent():",
        f"            with Tabs(value={built_tabs[0][1]!r}):",
    ]
    for name, value, body in built_tabs:
        parts += [f'                with Tab({name!r}, value={value!r}):', "                    with Column(gap=5):", body]
    return "\n".join(parts) + "\n"


TEMPLATES = {"dashboard": dashboard}


def write_app(spec: dict) -> None:
    name = spec.get("template", "dashboard")
    params = spec.get("params", {})
    if name not in TEMPLATES:
        raise ValueError(f"Unknown template {name!r}.")
    source = TEMPLATES[name](**params)
    compile(source, "<generated_app>", "exec")
    GENERATED.write_text(source, encoding="utf-8")
    os.utime(GENERATED, None)
    print(f"  → wrote {GENERATED.name}")


class PrefabServer:
    def __init__(self, target: Path, log_path: Path):
        self.target = target
        self.log_path = log_path
        self._proc: subprocess.Popen | None = None
        self._log = None

    def _serve_argv(self) -> tuple[str, str]:
        cwd = self.target.parent.resolve()
        resolved = self.target.resolve()
        try:
            rel = resolved.relative_to(cwd)
        except ValueError:
            rel = resolved
        return str(cwd), rel.as_posix()

    def start(self) -> None:
        self._log = open(self.log_path, "a", encoding="utf-8", errors="replace")
        self._log.write("\n===== restart =====\n")
        self._log.flush()
        cwd, target_arg = self._serve_argv()
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        self._proc = subprocess.Popen(
            ["prefab", "serve", target_arg],
            cwd=cwd,
            stdout=self._log,
            stderr=subprocess.STDOUT,
            env=env,
        )

    def stop(self) -> None:
        if self._proc:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait()
            self._proc = None
        if self._log:
            self._log.close()
            self._log = None

    def restart(self) -> None:
        self.stop()
        self.start()


def tail_log(log_path: Path, n: int = 30) -> str:
    try:
        return "\n".join(log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-n:])
    except Exception as e:
        return str(e)


def save_backup() -> None:
    bp = HERE / ".last_good_app.py"
    if GENERATED.exists():
        bp.write_text(GENERATED.read_text(encoding="utf-8"), encoding="utf-8")


def restore_backup() -> bool:
    bp = HERE / ".last_good_app.py"
    if bp.exists():
        GENERATED.write_text(bp.read_text(encoding="utf-8"), encoding="utf-8")
        return True
    return False
