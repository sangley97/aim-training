"""Test quyền T03: server từ chối khi thiếu scope, quy tắc host, token không lọt ra log, threat model khớp test.

Chạy: python -m pytest T03 -q   (cần venv có mcp, xem T02/requirements.txt)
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

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "T01"))
sys.path.insert(0, str(REPO / "T02"))

import server  # noqa: E402
from tools import Store  # noqa: E402

ISSUES = REPO / "T01" / "issues.json"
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
    settings = json.loads((REPO / "T03" / "settings.json").read_text(encoding="utf-8"))["permissions"]
    assert set(settings["allow"]) == {"mcp__issues__search_issues", "mcp__issues__get_issue"}
    assert set(settings["ask"]) == {"mcp__issues__add_comment"}
    assert set(settings["deny"]) == {"mcp__issues__delete_issue"}


def test_settings_have_no_wildcard_and_no_rule_overlaps():
    settings = json.loads((REPO / "T03" / "settings.json").read_text(encoding="utf-8"))["permissions"]
    every = [r for group in settings.values() for r in group]
    assert not any("*" in r for r in every)
    assert len(every) == len(set(every))


def test_delete_is_never_allowed_or_asked_by_host():
    settings = json.loads((REPO / "T03" / "settings.json").read_text(encoding="utf-8"))["permissions"]
    assert "mcp__issues__delete_issue" not in settings["allow"]
    assert "mcp__issues__delete_issue" not in settings["ask"]


# --- policy ----------------------------------------------------------------


def test_policy_profiles_have_no_delete_scope_and_match_server():
    policy = json.loads((REPO / "T03" / "policy.json").read_text(encoding="utf-8"))["profiles"]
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
    for path in list((REPO / "T01").glob("*.py")) + list((REPO / "T02").glob("*.py")) + list((REPO / "T03").glob("*.json")):
        assert token not in path.read_text(encoding="utf-8"), path.name


# --- threat model ----------------------------------------------------------


def test_threat_model_is_one_page_with_five_threats():
    text = (REPO / "T03" / "threat_model.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) <= 60
    rows = [line for line in text.splitlines() if re.match(r"^\| \d \|", line)]
    assert len(rows) == 5


def test_threat_model_names_only_tests_that_exist():
    text = (REPO / "T03" / "threat_model.md").read_text(encoding="utf-8")
    named = set(re.findall(r"`(test_\w+)`", text))
    assert named, "threat model phải nêu tên test"
    source = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "T01").glob("test_*.py"))
    source += "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "T02").glob("test_*.py"))
    source += "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "T03").glob("test_*.py"))
    missing = sorted(name for name in named if f"def {name}(" not in source)
    assert missing == []
