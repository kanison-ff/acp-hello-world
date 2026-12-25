# acp-hello-world

ตัวอย่างการควบคุม **Codex CLI** จาก Python ผ่าน [Agent Client Protocol (ACP)](https://agentclientprotocol.com)
โดยใช้ [`agent-client-protocol`](https://github.com/agentclientprotocol/python-sdk) (Python SDK)

```
Python (ACP Client)  <-- JSON-RPC over stdio -->  codex-acp  -->  Codex
```

โปรเจกต์นี้เป็น **client** ที่ spawn `codex-acp` (ACP adapter ของ Codex) เป็น subprocess,
ส่ง prompt, รับ streaming update และตอบ permission request

## Prerequisites

- Python 3.12+ และ [uv](https://docs.astral.sh/uv/)
- Codex CLI ที่ login แล้ว (`codex login`) หรือตั้ง `OPENAI_API_KEY`
- ACP adapter: [`codex-acp`](https://github.com/zed-industries/codex-acp)
  - `brew install codex-acp` หรือใช้ `npx` (ดูด้านล่าง)

## Run

```bash
uv sync

# One-shot
uv run examples/hello.py "สรุปไฟล์ใน repo นี้"

# Interactive chat
uv run examples/chat.py

# อนุมัติ permission อัตโนมัติ (ระวัง: Codex แก้ไฟล์/รันคำสั่งได้เลย)
uv run examples/hello.py --yolo "สร้างไฟล์ hello.txt"
```

ใช้ command อื่นแทน `codex-acp` ได้ด้วย env:

```bash
CODEX_ACP_COMMAND="npx -y @zed-industries/codex-acp" uv run examples/hello.py
```

## Structure

| ไฟล์ | หน้าที่ |
| --- | --- |
| `src/acp_codex_demo/session.py` | spawn Codex, `initialize`, `new_session`, `prompt` |
| `src/acp_codex_demo/client.py` | `Client` callback: `session_update` (streaming), `request_permission` |
| `examples/hello.py` | one-shot prompt |
| `examples/chat.py` | interactive chat หลายรอบ |

## Flow โดยย่อ

1. `spawn_agent_process(client, "codex-acp")` เปิด subprocess และเชื่อม stdio
2. `conn.initialize(protocol_version=PROTOCOL_VERSION)` เจรจา capability
3. `conn.new_session(cwd=..., mcp_servers=[])` สร้าง session
4. `conn.prompt(session_id=..., prompt=[TextContentBlock(type="text", text=...)])` ส่งข้อความ — ระหว่างที่รอ Codex จะเรียก `session_update` (ข้อความ/thought/tool call) และ `request_permission` กลับมาที่ client

## Troubleshooting

- `Unhandled error while handling notification method=quota/status_update` — `codex-acp` ส่ง notification
  นอก spec ที่ SDK ไม่รู้จัก เป็นแค่ log ไม่กระทบผลลัพธ์ (โค้ดตัวอย่างปิด log นี้ไว้แล้วใน `session.py`)
- `Model metadata for ... not found` — warning จาก Codex เมื่อใช้ model ที่ไม่อยู่ใน catalog ตั้ง model ใน `~/.codex/config.toml`
