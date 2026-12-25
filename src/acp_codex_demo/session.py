"""Helper สำหรับเปิด Codex ผ่าน ACP: spawn process -> initialize -> new_session"""

import logging
import os
import shlex
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from acp import PROTOCOL_VERSION, spawn_agent_process
from acp.interfaces import Client
from acp.schema import TextContentBlock

# `codex-acp` คือ ACP adapter ของ Codex CLI (https://github.com/zed-industries/codex-acp)
# เปลี่ยนได้ด้วย env CODEX_ACP_COMMAND เช่น "npx -y @zed-industries/codex-acp"
DEFAULT_COMMAND = "codex-acp"

# codex-acp ส่ง notification นอก spec (เช่น quota/status_update) ที่ SDK ไม่รู้จัก
# SDK จะ log traceback แต่ไม่กระทบการทำงาน จึงลดระดับ log ของ connection ลง
logging.getLogger("acp.connection").setLevel(logging.CRITICAL)


def agent_command() -> list[str]:
    return shlex.split(os.environ.get("CODEX_ACP_COMMAND", DEFAULT_COMMAND))


class CodexSession:
    def __init__(self, conn, session_id: str) -> None:
        self._conn = conn
        self.session_id = session_id

    async def prompt(self, text: str) -> str:
        """ส่ง prompt หนึ่งรอบ แล้วคืน stop_reason (เช่น end_turn)"""
        response = await self._conn.prompt(
            session_id=self.session_id,
            prompt=[TextContentBlock(type="text", text=text)],
        )
        return response.stop_reason

    async def cancel(self) -> None:
        await self._conn.cancel(session_id=self.session_id)


@asynccontextmanager
async def open_codex(client: Client, cwd: str | None = None) -> AsyncIterator[CodexSession]:
    program, *args = agent_command()
    async with spawn_agent_process(client, program, *args) as (conn, _process):
        await conn.initialize(protocol_version=PROTOCOL_VERSION)
        session = await conn.new_session(cwd=str(Path(cwd or os.getcwd()).resolve()), mcp_servers=[])
        yield CodexSession(conn, session.session_id)
