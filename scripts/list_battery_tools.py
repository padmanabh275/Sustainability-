import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import server


async def main() -> None:
    tools = await server.mcp.list_tools()
    for t in tools:
        if "battery" in t.name or "process" in t.name or "Photo" in t.name:
            print(t.name)


asyncio.run(main())
