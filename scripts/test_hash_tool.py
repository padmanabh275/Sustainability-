import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastmcp.server.providers.addressing import hashed_backend_name

import server


async def main() -> None:
    name = hashed_backend_name("BatteryPhotoCheck", "process_sample_photo")
    tool = await server.mcp.get_tool_by_hash(name.split("_", 1)[0], "process_sample_photo")
    print("resolved:", tool.name if tool else None)
    if tool:
        result = await tool.run({"photo_id": "4", "component_id": "synthetic_demo"})
        print("has prefab:", "$prefab" in (result.structured_content or {}))


asyncio.run(main())
