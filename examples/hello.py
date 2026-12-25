"""One-shot: ส่ง prompt เดียวให้ Codex แล้วดูผลลัพธ์แบบ streaming

    uv run examples/hello.py "อธิบายโปรเจกต์นี้สั้นๆ"
"""

import argparse
import asyncio

from acp_codex_demo.client import CodexClient
from acp_codex_demo.session import open_codex


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="?", default="Say hello in one sentence.")
    parser.add_argument("--cwd", default=None, help="working directory ของ Codex")
    parser.add_argument("--yolo", action="store_true", help="อนุมัติ permission อัตโนมัติ")
    args = parser.parse_args()

    async with open_codex(CodexClient(auto_approve=args.yolo), cwd=args.cwd) as codex:
        stop_reason = await codex.prompt(args.prompt)
        print(f"\n\n[done] stop_reason={stop_reason}")


if __name__ == "__main__":
    asyncio.run(main())
