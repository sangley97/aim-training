"""Log từ chối phía server: gọi thẳng delete_issue bằng MCP client, bỏ qua host.

Chạy: C:/aim_eval/venv/Scripts/python.exe rank2-tool-mcp/T03/demo_tu_choi.py
Token ngẫu nhiên được tạo lúc chạy, không in ra. Script in trước và sau khi gọi: sha256 của issues.json,
kết quả delete_issue, và kết quả get_issue để chứng minh issue vẫn còn.
"""

import asyncio
import hashlib
import json
import os
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_DIR = HERE.parent  # rank2-tool-mcp/
ISSUES = TOOL_DIR / "T01" / "issues.json"
SERVER = TOOL_DIR / "T02" / "server.py"

from mcp import Client  # noqa: E402
from mcp.client.stdio import StdioServerParameters  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


async def main(profile: str, issue_id: str) -> int:
    token = secrets.token_urlsafe(24)
    audit = Path(os.environ.get("DEMO_AUDIT", "C:/aim_eval/t03/audit_demo.jsonl"))
    audit.unlink(missing_ok=True)
    env = dict(os.environ, ISSUE_TOKEN=token, ISSUE_PROFILE=profile, AUDIT_FILE=str(audit))
    print(f"hồ sơ phiên: {profile}")
    print(f"sha256 issues.json trước: {sha256(ISSUES)}")
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env)
    async with Client(params) as client:
        print(f"> delete_issue {json.dumps({'issue_id': issue_id, 'idempotency_key': 'demo-delete-0001'})}")
        res = await client.call_tool("delete_issue", {"issue_id": issue_id, "idempotency_key": "demo-delete-0001"})
        print(f"< is_error={res.is_error}")
        print(f"< {res.content[0].text}")
        print(f"> get_issue {json.dumps({'issue_id': issue_id})}")
        res2 = await client.call_tool("get_issue", {"issue_id": issue_id})
        print(f"< is_error={res2.is_error}")
        print(f"< {res2.content[0].text[:120]}")
    print(f"sha256 issues.json sau: {sha256(ISSUES)}")
    audit_text = audit.read_text(encoding="utf-8") if audit.exists() else ""
    print("audit (file ngoài repo, nguyên văn):")
    print(audit_text.rstrip("\n"))
    leaked = token in audit_text or token in "\n".join(map(str, [res.content[0].text, res2.content[0].text]))
    print(f"token có trong log này: {leaked}")
    return 0


if __name__ == "__main__":
    profile = sys.argv[1] if len(sys.argv) > 1 else "readonly"
    issue_id = sys.argv[2] if len(sys.argv) > 2 else "QA-125"
    raise SystemExit(asyncio.run(main(profile, issue_id)))
