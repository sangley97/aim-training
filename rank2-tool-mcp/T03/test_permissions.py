"""Test quyền T03: server từ chối khi thiếu scope, quy tắc host, token không lọt ra log, threat model khớp test.

Chạy: python -m pytest rank2-tool-mcp/T03 -q   (cần venv có mcp, xem rank2-tool-mcp/T02/requirements.txt)
Không cần API key và không gọi mạng.
"""

import asyncio
import copy
import hashlib
import json
import re
import secrets
import sys
from pathlib import Path

import pytest
from mcp import Client

TOOL_DIR = Path(__file__).resolve().parents[1]  # rank2-tool-mcp/
REPO = next((p for p in Path(__file__).resolve().parents if (p / ".git").exists()), TOOL_DIR.parent)
sys.path.insert(0, str(TOOL_DIR / "T01"))
sys.path.insert(0, str(TOOL_DIR / "T02"))

import server  # noqa: E402
from tools import Store  # noqa: E402

ISSUES = TOOL_DIR / "T01" / "issues.json"
READ = frozenset({"issues:read"})
COMMENTER = frozenset({"issues:read", "comments:write"})
FULL = frozenset({"issues:read", "comments:write", "issues:delete"})
PROFILE_SCOPES = {"readonly": READ, "commenter": COMMENTER}


def _run(coro):
    return asyncio.run(coro)


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _state(store):
    return json.dumps(store.issues, ensure_ascii=False, sort_keys=True)


async def _client(scopes, store, fn):
    mcp = server.build_server(store, scopes)
    async with Client(mcp) as client:
        return await fn(client)


def _with(scopes, store, fn):
    return _run(_client(scopes, store, fn))


def _error_code(text):
    if text.startswith("Error executing tool "):
        text = text[text.index("{") :]
    return json.loads(text)["code"]


# --- quy tắc host ----------------------------------------------------------


def test_settings_rules_are_exact():
    settings = json.loads((TOOL_DIR / "T03" / "settings.json").read_text(encoding="utf-8"))["permissions"]
    assert set(settings["allow"]) == {"mcp__issues__search_issues", "mcp__issues__get_issue"}
    assert set(settings["ask"]) == {"mcp__issues__add_comment"}
    assert set(settings["deny"]) == {"mcp__issues__delete_issue"}


def test_settings_have_no_wildcard_and_no_rule_overlaps():
    settings = json.loads((TOOL_DIR / "T03" / "settings.json").read_text(encoding="utf-8"))["permissions"]
    every = [r for group in settings.values() for r in group]
    assert not any("*" in r for r in every)
    assert len(every) == len(set(every))


def test_delete_is_never_allowed_or_asked_by_host():
    settings = json.loads((TOOL_DIR / "T03" / "settings.json").read_text(encoding="utf-8"))["permissions"]
    assert "mcp__issues__delete_issue" not in settings["allow"]
    assert "mcp__issues__delete_issue" not in settings["ask"]


# --- policy ----------------------------------------------------------------


def test_policy_profiles_have_no_delete_scope_and_match_server():
    policy = json.loads((TOOL_DIR / "T03" / "policy.json").read_text(encoding="utf-8"))["profiles"]
    for name, entry in policy.items():
        assert "issues:delete" not in entry["scopes"], name
    for name, scopes in PROFILE_SCOPES.items():
        assert set(policy[name]["scopes"]) == scopes, name


# --- server từ chối --------------------------------------------------------


@pytest.mark.parametrize("profile", ["readonly", "commenter"])
def test_server_refuses_delete_for_each_profile(profile):
    store = Store()
    before_state = _state(store)
    before_file = _sha(ISSUES)

    async def call(client):
        return await client.call_tool("delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-threat-01"})

    res = _with(PROFILE_SCOPES[profile], store, call)
    assert res.is_error is True
    assert _error_code(res.content[0].text) == "PERMISSION_DENIED"
    assert store.deletes == []
    assert _state(store) == before_state
    assert _sha(ISSUES) == before_file


def test_positive_control_delete_works_only_with_scope():
    """Đối chứng: cùng lệnh gọi thành công khi hồ sơ có issues:delete, nên lỗi trên là do quyền."""
    store = Store()

    async def call(client):
        return await client.call_tool("delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-threat-02"})

    res = _with(FULL, store, call)
    assert res.is_error is False
    assert store.deletes == ["QA-125"]


def test_delete_replay_with_scope_deletes_once():
    store = Store()
    args = {"issue_id": "QA-125", "idempotency_key": "key-threat-03"}

    async def call(client):
        first = await client.call_tool("delete_issue", args)
        second = await client.call_tool("delete_issue", copy.deepcopy(args))
        return first, second

    first, second = _with(FULL, store, call)
    assert first.is_error is False and second.is_error is False
    assert store.deletes == ["QA-125"]


def test_readonly_cannot_comment_either_and_state_unchanged():
    store = Store()
    before = _state(store)

    async def call(client):
        return await client.call_tool("add_comment", {"issue_id": "QA-125", "body": "x", "idempotency_key": "key-threat-04"})

    res = _with(READ, store, call)
    assert _error_code(res.content[0].text) == "PERMISSION_DENIED"
    assert _state(store) == before


# --- token ----------------------------------------------------------------


def test_token_never_leaks_into_logs_or_results(caplog, capsys):
    """Token ngẫu nhiên. Gây đủ loại lỗi rồi quét log, kết quả, stdout và stderr."""
    token = secrets.token_urlsafe(32)
    caplog.set_level("DEBUG")
    store = Store()

    async def scenario(client):
        outputs = []
        for name, args in [
            ("delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-leak-0001"}),
            ("delete_issue", {"issue_id": "QA-999", "idempotency_key": "key-leak-0002"}),
            ("get_issue", {"issue_id": "bad"}),
            ("add_comment", {"issue_id": "QA-106", "body": "", "idempotency_key": "key-leak-0003"}),
            ("search_issues", {"query": None, "status": "dang_mo"}),
            ("drop_table", {}),
        ]:
            res = await client.call_tool(name, args)
            outputs.append(str(res.content))
        return outputs

    outputs = _with(READ, store, scenario)
    assert len(outputs) == 6
    blob = "\n".join(outputs) + "\n" + caplog.text
    captured = capsys.readouterr()
    blob += captured.out + captured.err
    assert token not in blob
    for path in list((TOOL_DIR / "T01").glob("*.py")) + list((TOOL_DIR / "T02").glob("*.py")) + list((TOOL_DIR / "T03").glob("*.json")):
        assert token not in path.read_text(encoding="utf-8"), path.name


# --- threat model ----------------------------------------------------------


def test_threat_model_is_one_page_with_five_threats():
    text = (TOOL_DIR / "T03" / "threat_model.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) <= 60
    rows = [line for line in text.splitlines() if re.match(r"^\| \d \|", line)]
    assert len(rows) == 5


def test_threat_model_names_only_tests_that_exist():
    text = (TOOL_DIR / "T03" / "threat_model.md").read_text(encoding="utf-8")
    named = set(re.findall(r"`(test_\w+)`", text))
    assert named, "threat model phải nêu tên test"
    source = "\n".join(p.read_text(encoding="utf-8") for p in (TOOL_DIR / "T01").glob("test_*.py"))
    source += "\n".join(p.read_text(encoding="utf-8") for p in (TOOL_DIR / "T02").glob("test_*.py"))
    source += "\n".join(p.read_text(encoding="utf-8") for p in (TOOL_DIR / "T03").glob("test_*.py"))
    missing = sorted(name for name in named if f"def {name}(" not in source)
    assert missing == []


# --- audit log (bước 2) -----------------------------------------------------

import os  # noqa: E402
import subprocess  # noqa: E402
from mcp.client.stdio import StdioServerParameters  # noqa: E402

REQUIRED_AUDIT_KEYS = {"ts", "profile", "tool", "issue_id", "result", "code"}


def test_audit_records_writes_and_denials_only():
    store = Store()
    lines = []
    body_marker = "BINH_LUAN_BI_MAT_" + secrets.token_hex(6)

    async def scenario(client):
        await client.call_tool("get_issue", {"issue_id": "QA-104"})
        await client.call_tool("delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-audit-01"})
        await client.call_tool("add_comment", {"issue_id": "QA-106", "body": body_marker, "idempotency_key": "key-audit-02"})

    mcp = server.build_server(store, COMMENTER, profile="commenter", audit_sink=lines.append)

    async def run_it():
        async with Client(mcp) as client:
            await scenario(client)

    _run(run_it())
    records = [json.loads(line) for line in lines]
    assert [(r["tool"], r["result"], r["code"]) for r in records] == [
        ("delete_issue", "denied", "PERMISSION_DENIED"),
        ("add_comment", "ok", None),
    ]
    for r in records:
        assert set(r) == REQUIRED_AUDIT_KEYS
        assert r["profile"] == "commenter"
    assert records[0]["issue_id"] == "QA-125" and records[1]["issue_id"] == "QA-106"
    assert body_marker not in "\n".join(lines)


def test_audit_drops_issue_id_that_is_not_a_valid_code():
    lines = []
    mcp = server.build_server(Store(), READ, profile="readonly", audit_sink=lines.append)

    async def run_it():
        async with Client(mcp) as client:
            await client.call_tool("delete_issue", {"issue_id": "ten-bi-mat-khong-phai-ma", "idempotency_key": "key-audit-03"})

    _run(run_it())
    assert json.loads(lines[0])["issue_id"] is None


def test_audit_file_must_be_outside_repo():
    inside = REPO / "rank2-tool-mcp" / "T03" / "audit.jsonl"  # trong repo, phải bị từ chối
    with pytest.raises(server.StartupError):
        server.audit_target({"AUDIT_FILE": str(inside)})
    outside = Path(os.environ.get("TEMP", "/tmp")) / "audit_ngoai_repo.jsonl"
    assert server.audit_target({"AUDIT_FILE": str(outside)}) == outside.resolve()
    assert server.audit_target({}) is None


def test_token_never_in_audit_file_stderr_or_stdout(tmp_path, capfd):
    """Server thật qua stdio, audit ghi ra file ngoài repo. Quét audit, stdout, stderr và kết quả."""
    token = secrets.token_urlsafe(32)
    body_marker = "BINH_LUAN_STDIO_" + secrets.token_hex(6)
    audit_file = tmp_path / "audit.jsonl"
    env = dict(os.environ, ISSUE_TOKEN=token, ISSUE_PROFILE="commenter", AUDIT_FILE=str(audit_file))
    seen = []

    async def scenario():
        params = StdioServerParameters(command=sys.executable, args=[str(TOOL_DIR / "T02" / "server.py")], env=env)
        async with Client(params) as client:
            seen.append(str((await client.call_tool("delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-stdio-audit-1"})).content))
            seen.append(str((await client.call_tool("add_comment", {"issue_id": "QA-106", "body": body_marker, "idempotency_key": "key-stdio-audit-2"})).content))
            seen.append(str((await client.call_tool("get_issue", {"issue_id": "QA-106"})).content))

    _run(scenario())
    audit = audit_file.read_text(encoding="utf-8")
    records = [json.loads(line) for line in audit.splitlines()]
    assert [(r["tool"], r["result"]) for r in records] == [("delete_issue", "denied"), ("add_comment", "ok")]
    captured = capfd.readouterr()
    everything = audit + "\n".join(seen) + captured.out + captured.err
    assert token not in everything
    assert body_marker not in audit
    assert body_marker not in captured.err
