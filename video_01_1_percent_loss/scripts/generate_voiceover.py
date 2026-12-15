#!/usr/bin/env python3
"""Generate narration only when edge-tts and network access are available."""
import asyncio, importlib.util, pathlib
if not importlib.util.find_spec('edge_tts'):
 raise SystemExit('edge-tts is not installed in this runtime. No fake audio is generated.')
from edge_tts import Communicate
async def main():
 raise SystemExit('Review script dialogue in build_video.py, then wire edge-tts scene calls here; no audio generated in this render.')
asyncio.run(main())
