"""ACP client ที่รับ event จาก Codex แล้วพิมพ์ออกหน้าจอ"""

from typing import Any

from acp.interfaces import Client
from acp.schema import (
    AgentMessageChunk,
    AgentThoughtChunk,
    AllowedOutcome,
    DeniedOutcome,
    RequestPermissionResponse,
    TextContentBlock,
    ToolCallProgress,
    ToolCallStart,
)


class CodexClient(Client):
    """Callback ที่ Codex (ฝั่ง agent) เรียกกลับมาหาเรา"""

    def __init__(self, auto_approve: bool = False) -> None:
        self.auto_approve = auto_approve

    async def session_update(self, session_id: str, update: Any, **kwargs: Any) -> None:
        if isinstance(update, AgentMessageChunk):
            if isinstance(update.content, TextContentBlock):
                print(update.content.text, end="", flush=True)
        elif isinstance(update, AgentThoughtChunk):
            if isinstance(update.content, TextContentBlock):
                print(f"\033[2m{update.content.text}\033[0m", end="", flush=True)
        elif isinstance(update, ToolCallStart):
            print(f"\n[tool] {update.title} ({update.status})", flush=True)
        elif isinstance(update, ToolCallProgress):
            print(f"[tool] {update.tool_call_id} -> {update.status}", flush=True)

    async def request_permission(
        self, options: list[Any], session_id: str, tool_call: Any, **kwargs: Any
    ) -> RequestPermissionResponse:
        print(f"\n[permission] Codex ขออนุญาต: {tool_call.title or tool_call.tool_call_id}")
        for index, option in enumerate(options):
            print(f"  {index}) {option.name} [{option.kind}]")

        if self.auto_approve:
            allow = next((o for o in options if o.kind.startswith("allow")), None)
            return self._select(allow)

        answer = input("เลือกหมายเลข (Enter = ปฏิเสธ): ").strip()
        if answer.isdigit() and int(answer) < len(options):
            return self._select(options[int(answer)])
        return self._select(None)

    @staticmethod
    def _select(option: Any | None) -> RequestPermissionResponse:
        if option is None:
            return RequestPermissionResponse(outcome=DeniedOutcome(outcome="cancelled"))
        return RequestPermissionResponse(
            outcome=AllowedOutcome(option_id=option.option_id, outcome="selected")
        )

    async def read_text_file(self, *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError

    async def write_text_file(self, *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError
