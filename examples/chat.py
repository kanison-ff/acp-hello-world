"""Interactive chat: คุยหลายรอบใน session เดียว (พิมพ์ exit เพื่อออก)

    uv run examples/chat.py
"""

import argparse
import asyncio

from acp_codex_demo.client import CodexClient
from acp_codex_demo.session import open_codex


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cwd", default=None)
    parser.add_argument("--yolo", action="store_true")
    args = parser.parse_args()

    async with open_codex(CodexClient(auto_approve=args.yolo), cwd=args.cwd) as codex:
        print(f"session: {codex.session_id} (พิมพ์ exit เพื่อออก)")
        while True:
            try:
                text = await asyncio.to_thread(input, "\nyou> ")
            except (EOFError, KeyboardInterrupt):
                break
            if text.strip() in {"exit", "quit"}:
                break
            if not text.strip():
                continue
            print("codex> ", end="", flush=True)
            await codex.prompt(text)
        print()


if __name__ == "__main__":
    asyncio.run(main())
