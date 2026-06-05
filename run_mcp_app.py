"""Launch Option C — in-browser battery photo upload via FastMCP Apps."""
from __future__ import annotations

import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DEFAULT_MCP_PORT = 8000
DEFAULT_DEV_PORT = 8080


def _fastmcp_cmd() -> str:
    found = shutil.which("fastmcp")
    if found:
        return found
    for name in ("fastmcp.exe", "fastmcp"):
        candidate = Path(sys.executable).resolve().parent / name
        if candidate.exists():
            return str(candidate)
    raise SystemExit(
        "fastmcp CLI not found. Install with: pip install 'fastmcp[apps]'"
    )


def _port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, port)) == 0


def _pick_port(preferred: int, fallbacks: tuple[int, ...]) -> int:
    for port in (preferred, *fallbacks):
        if not _port_in_use(port):
            return port
    raise SystemExit(
        f"Ports {preferred} and fallbacks {fallbacks} are all in use. "
        "Close other dev servers or run: fastmcp dev apps server.py --mcp-port 8010 --dev-port 8090"
    )


if __name__ == "__main__":
    mcp_port = _pick_port(DEFAULT_MCP_PORT, (8001, 8010, 8020))
    dev_port = _pick_port(DEFAULT_DEV_PORT, (8081, 8090, 8091))

    if mcp_port != DEFAULT_MCP_PORT or dev_port != DEFAULT_DEV_PORT:
        print(f"Using MCP port {mcp_port} and dev UI port {dev_port} (defaults were busy).")

    print(f"Open http://localhost:{dev_port} and launch battery_upload_app")
    print(
        "Note: WinError 10054 / ConnectionResetError in the terminal is harmless on Windows "
        "when the browser closes a connection — ignore it if the UI loads."
    )

    subprocess.run(
        [
            _fastmcp_cmd(),
            "dev",
            "apps",
            str(ROOT / "server.py"),
            "--mcp-port",
            str(mcp_port),
            "--dev-port",
            str(dev_port),
        ],
        cwd=ROOT,
        check=False,
    )
