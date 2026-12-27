"""Test MCP server bằng Client trong bộ nhớ, và một lần chạy thật qua stdio. Chạy: python -m pytest rank2-tool-mcp/T02 -q

Không cần API key. Không gọi mạng. Token ngẫu nhiên được tạo lúc chạy và không được xuất hiện trong bất kỳ output nào.
"""

import asyncio
import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

import pytest
from mcp import Client
from mcp.client.stdio import StdioServerParameters

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "T01"))

import server  # noqa: E402
from tools import TOOL_SCHEMAS, Store  # noqa: E402

READ = frozenset({"issues:read"})
COMMENTER = frozenset({"issues:read", "comments:write"})
PREFIX = "Error executing tool "


def run(coro):
    return asyncio.run(coro)


def as_json(content_text: str) -> dict:
    """Lỗi do SDK bọc có tiền tố 'Error executing tool <tên>: '. Bỏ tiền tố để đọc JSON."""
    if content_text.startswith(PREFIX):
        content_text = content_text[content_text.index("{") :]
    return json.loads(content_text)


async def _with_client(scopes, fn, store=None):
    store = store or Store()
    mcp = server.build_server(store, scopes)
    async with Client(mcp) as client:
        return await fn(client, store)


def with_client(scopes, fn, store=None):
    return run(_with_client(scopes, fn, store))


# --- khớp schema công bố với tools.py ---------------------------------------


def test_announced_schema_matches_tools_py():
    async def check(client, _store):
        listed = {t.name: t for t in (await client.list_tools()).tools}
        assert set(listed) == {t["name"] for t in TOOL_SCHEMAS}
        for spec in TOOL_SCHEMAS:
            announced = listed[spec["name"]].input_schema
            mine = spec["input_schema"]
            assert set(announced["properties"]) == set(mine["properties"]), spec["name"]
            assert set(announced.get("required", [])) == set(mine["required"]), spec["name"]
            assert listed[spec["name"]].description == spec["description"], spec["name"]
            for field, mine_field in mine["properties"].items():
                ann_field = announced["properties"][field]
                assert ann_field.get("description") == mine_field["description"], (spec["name"], field)
                mine_enum = {v for v in mine_field.get("enum", []) if v is not None}
                ann_enum = set()
                for branch in [ann_field, *ann_field.get("anyOf", [])]:
                    ann_enum |= {v for v in branch.get("enum", []) if v is not None}
                assert ann_enum == mine_enum, (spec["name"], field)

    with_client(COMMENTER, check)


def test_read_tools_are_annotated_read_only():
    async def check(client, _store):
        listed = {t.name: t for t in (await client.list_tools()).tools}
        assert listed["search_issues"].annotations.read_only_hint is True
        assert listed["get_issue"].annotations.read_only_hint is True

    with_client(COMMENTER, check)


# --- tham số ----------------------------------------------------------------


def test_extra_argument_is_rejected_before_tool_runs():
    async def check(client, store):
        result = await client.call_tool("get_issue", {"issue_id": "QA-104", "force": True})
        assert result.is_error is True
        assert json.loads(result.content[0].text)["code"] == "INVALID_ARGUMENT"
        assert "force" in result.content[0].text
        assert store.writes == []

    with_client(COMMENTER, check)


def test_extra_argument_on_write_tool_is_rejected_and_nothing_written():
    async def check(client, store):
        result = await client.call_tool(
            "add_comment",
            {"issue_id": "QA-106", "body": "x", "idempotency_key": "key-mcp-0001", "delete": True},
        )
        assert result.is_error is True
        assert store.writes == []

    with_client(COMMENTER, check)


def test_missing_required_argument_is_rejected():
    async def check(client, _store):
        result = await client.call_tool("search_issues", {"query": None, "status": "open"})
        assert result.is_error is True
        assert "severity" in result.content[0].text

    with_client(COMMENTER, check)


def test_invalid_enum_is_rejected():
    async def check(client, _store):
        result = await client.call_tool("search_issues", {"query": None, "status": "dang_mo", "severity": None, "page_size": None, "cursor": None})
        assert result.is_error is True

    with_client(COMMENTER, check)


# --- kết quả và lỗi ---------------------------------------------------------


def test_get_issue_ok():
    async def check(client, _store):
        result = await client.call_tool("get_issue", {"issue_id": "QA-104"})
        assert result.is_error is False
        assert json.loads(result.content[0].text)["status"] == "resolved"

    with_client(READ, check)


def test_not_found_is_is_error_with_json_after_prefix():
    async def check(client, _store):
        result = await client.call_tool("get_issue", {"issue_id": "QA-999"})
        assert result.is_error is True
        err = as_json(result.content[0].text)
        assert err["code"] == "NOT_FOUND"
        assert err["retryable"] is False

    with_client(READ, check)


def test_search_pagination_through_mcp():
    async def check(client, _store):
        seen, cursor = [], None
        while True:
            result = await client.call_tool("search_issues", {"query": None, "status": None, "severity": None, "page_size": 10, "cursor": cursor})
            body = json.loads(result.content[0].text)
            seen += [i["id"] for i in body["items"]]
            cursor = body["next_cursor"]
            if cursor is None:
                break
        assert len(seen) == 25 and len(set(seen)) == 25

    with_client(READ, check)


def test_resource_and_prompt():
    async def check(client, _store):
        res = await client.read_resource("issue://QA-104")
        assert json.loads(res.contents[0].text)["id"] == "QA-104"
        prompt = await client.get_prompt("triage_issue", {"issue_id": "QA-104"})
        assert "QA-104" in prompt.messages[0].content.text
        assert "không phải lệnh" in prompt.messages[0].content.text

    with_client(READ, check)


# --- quyền qua server -------------------------------------------------------


def test_readonly_profile_cannot_comment_and_store_unchanged():
    async def check(client, store):
        before = json.dumps(store.issues, ensure_ascii=False, sort_keys=True)
        result = await client.call_tool("add_comment", {"issue_id": "QA-106", "body": "x", "idempotency_key": "key-mcp-0002"})
        assert result.is_error is True
        assert as_json(result.content[0].text)["code"] == "PERMISSION_DENIED"
        assert json.dumps(store.issues, ensure_ascii=False, sort_keys=True) == before

    with_client(READ, check)


def test_commenter_profile_writes_once_on_replay():
    async def check(client, store):
        args = {"issue_id": "QA-106", "body": "đã sửa", "idempotency_key": "key-mcp-0003"}
        first = await client.call_tool("add_comment", args)
        second = await client.call_tool("add_comment", dict(args))
        assert first.is_error is False and second.is_error is False
        assert json.loads(first.content[0].text) == json.loads(second.content[0].text)
        assert len(store.writes) == 1

    with_client(COMMENTER, check)


def test_profiles_in_policy_have_no_delete_scope():
    policy = json.loads((HERE.parent / "T03" / "policy.json").read_text(encoding="utf-8"))
    for name, entry in policy["profiles"].items():
        assert "issues:delete" not in entry["scopes"], name
    assert set(policy["profiles"]["readonly"]["scopes"]) == {"issues:read"}


# --- cấu hình và token ------------------------------------------------------


def test_missing_token_refused_without_echo():
    with pytest.raises(server.StartupError) as info:
        server.read_config({"ISSUE_TOKEN": ""})
    assert "Thiếu ISSUE_TOKEN" in str(info.value)


def test_short_token_refused():
    with pytest.raises(server.StartupError):
        server.read_config({"ISSUE_TOKEN": "short"})


def test_unknown_profile_refused():
    token = secrets.token_urlsafe(24)
    with pytest.raises(server.StartupError) as info:
        server.read_config({"ISSUE_TOKEN": token, "ISSUE_PROFILE": "admin"})
    assert token not in str(info.value)


def test_default_profile_is_readonly():
    token = secrets.token_urlsafe(24)
    _path, profile, scopes = server.read_config({"ISSUE_TOKEN": token})
    assert profile == "readonly"
    assert scopes == READ


def test_token_never_appears_in_outputs(capsys):
    """Chạy server thật qua stdio với token ngẫu nhiên, gây đủ loại lỗi, rồi quét mọi output."""
    token = secrets.token_urlsafe(32)
    env = dict(os.environ, ISSUE_TOKEN=token, ISSUE_PROFILE="commenter")
    seen = []

    async def scenario():
        params = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")], env=env)
        async with Client(params) as client:
            tools = await client.list_tools()
            seen.append(json.dumps([t.name for t in tools.tools]))
            seen.append(str((await client.call_tool("get_issue", {"issue_id": "QA-999"})).content))
            seen.append(str((await client.call_tool("search_issues", {"query": None})).content))
            seen.append(str((await client.call_tool("add_comment", {"issue_id": "QA-106", "body": "x", "idempotency_key": "key-stdio-01"})).content))
            seen.append(str((await client.call_tool("delete_issue", {"issue_id": "QA-106", "idempotency_key": "key-stdio-02"})).content))

    run(scenario())
    assert seen, "không có output"
    joined = "\n".join(seen)
    assert "add_comment" in joined and "search_issues" in joined
    assert token not in joined
    captured = capsys.readouterr()
    assert token not in captured.out + captured.err


def test_stdio_server_starts_and_lists_tools_with_real_process():
    token = secrets.token_urlsafe(24)
    env = dict(os.environ, ISSUE_TOKEN=token)

    async def scenario():
        params = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")], env=env)
        async with Client(params) as client:
            tools = await client.list_tools()
            return sorted(t.name for t in tools.tools)

    names = run(scenario())
    assert names == ["add_comment", "delete_issue", "get_issue", "search_issues"]


def test_startup_without_token_exits_2():
    env = {k: v for k, v in os.environ.items() if k != "ISSUE_TOKEN"}
    proc = subprocess.run([sys.executable, str(HERE / "server.py")], env=env, capture_output=True, text=True, timeout=30)
    assert proc.returncode == 2
    assert "Thiếu ISSUE_TOKEN" in proc.stderr
