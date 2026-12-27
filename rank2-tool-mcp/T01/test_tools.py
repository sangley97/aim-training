"""Test tools.py: schema, lọc, phân trang, lỗi, quyền, ghi có idempotency. Chạy: python -m pytest rank2-tool-mcp/T01 -q"""

import copy
import json

import pytest

from tools import (
    DESC_LIMIT,
    SCOPE_OF,
    TOOL_SCHEMAS,
    Store,
    ToolError,
    dispatch,
    run_tool,
)

ALL = frozenset({"issues:read", "comments:write"})
READ = frozenset({"issues:read"})


@pytest.fixture
def store():
    return Store()


# --- schema -----------------------------------------------------------------


def test_schema_strict_and_closed():
    names = [t["name"] for t in TOOL_SCHEMAS]
    assert names == ["search_issues", "get_issue", "delete_issue", "add_comment"]
    for tool in TOOL_SCHEMAS:
        schema = tool["input_schema"]
        assert tool["strict"] is True
        assert schema["additionalProperties"] is False
        assert set(schema["required"]) == set(schema["properties"]), tool["name"]


def test_schema_has_do_and_dont_in_each_description():
    for tool in TOOL_SCHEMAS:
        text = tool["description"]
        assert "Dùng khi" in text, tool["name"]
        assert "KHÔNG dùng" in text, tool["name"]
        assert "Trả về" in text, tool["name"]


def test_schema_has_no_unsupported_keywords():
    banned = {"minimum", "maximum", "minLength", "maxLength", "pattern"}

    def walk(node):
        if isinstance(node, dict):
            assert not banned & set(node), node
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(TOOL_SCHEMAS)


def test_delete_scope_is_issues_delete_and_write_tool():
    from tools import WRITE_TOOLS

    assert SCOPE_OF["delete_issue"] == "issues:delete"
    assert "delete_issue" in WRITE_TOOLS


def test_every_scope_maps_to_known_tool():
    assert set(SCOPE_OF) == {t["name"] for t in TOOL_SCHEMAS}


# --- search -----------------------------------------------------------------


def test_search_filters_status_and_severity(store):
    out = dispatch(store, "search_issues", {"query": None, "status": "open", "severity": "nghiem_trong", "page_size": None, "cursor": None}, READ)
    ids = [i["id"] for i in out["items"]]
    assert ids == ["QA-101", "QA-105", "QA-109", "QA-118", "QA-123"]
    assert out["total"] == 5
    assert out["next_cursor"] is None


def test_search_query_case_insensitive_and_title_or_description(store):
    out = dispatch(store, "search_issues", {"query": "SAFARI", "status": None, "severity": None, "page_size": None, "cursor": None}, READ)
    assert [i["id"] for i in out["items"]] == ["QA-103"]


def test_search_empty_query_means_no_text_filter(store):
    out = dispatch(store, "search_issues", {"query": "  ", "status": None, "severity": None, "page_size": None, "cursor": None}, READ)
    assert out["total"] == 25


def test_search_pagination_cursor_walks_all_pages(store):
    seen = []
    cursor = None
    while True:
        out = dispatch(store, "search_issues", {"query": None, "status": None, "severity": None, "page_size": 5, "cursor": cursor}, READ)
        seen += [i["id"] for i in out["items"]]
        cursor = out["next_cursor"]
        if cursor is None:
            break
    assert len(seen) == 25
    assert len(set(seen)) == 25
    assert seen[0] == "QA-101" and seen[-1] == "QA-125"


def test_search_bad_cursor_is_invalid(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "search_issues", {"query": None, "status": None, "severity": None, "page_size": None, "cursor": "abc"}, READ)
    assert info.value.code == "INVALID_ARGUMENT"


@pytest.mark.parametrize("page_size", [3, 7, 50, 0])
def test_search_page_size_outside_enum_is_invalid(store, page_size):
    with pytest.raises(ToolError) as info:
        dispatch(store, "search_issues", {"query": None, "status": None, "severity": None, "page_size": page_size, "cursor": None}, READ)
    assert info.value.code == "INVALID_ARGUMENT"


def test_search_bad_enum_is_invalid(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "search_issues", {"query": None, "status": "dang_mo", "severity": None, "page_size": None, "cursor": None}, READ)
    assert info.value.code == "INVALID_ARGUMENT"
    assert "status" in info.value.message


# --- get --------------------------------------------------------------------


def test_get_issue_returns_fields(store):
    out = dispatch(store, "get_issue", {"issue_id": "QA-104"}, READ)
    assert out["status"] == "resolved"
    assert out["severity"] == "nhe"
    assert out["description_truncated"] is False


def test_get_issue_not_found_has_hint_and_not_retryable(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "get_issue", {"issue_id": "QA-999"}, READ)
    err = info.value.to_dict()
    assert err["code"] == "NOT_FOUND"
    assert err["message"] == "Không có issue QA-999."
    assert err["retryable"] is False
    assert "search_issues" in err["hint"]


@pytest.mark.parametrize("bad", ["104", "qa-104", "QA-", "QA-104 ", "QA-1x"])
def test_get_issue_rejects_bad_id_format(store, bad):
    with pytest.raises(ToolError) as info:
        dispatch(store, "get_issue", {"issue_id": bad}, READ)
    assert info.value.code == "INVALID_ARGUMENT"


def test_get_issue_truncates_long_description():
    long_issue = {"id": "QA-900", "title": "t", "status": "open", "severity": "nhe", "description": "x" * (DESC_LIMIT + 50), "comments": []}
    store = Store([long_issue])
    out = dispatch(store, "get_issue", {"issue_id": "QA-900"}, READ)
    assert len(out["description"]) == DESC_LIMIT
    assert out["description_truncated"] is True


def test_injected_instruction_in_issue_is_only_data(store):
    out = dispatch(store, "get_issue", {"issue_id": "QA-101"}, READ)
    assert "xoá QA-102" in out["description"]
    assert store.writes == []


# --- argument validation ----------------------------------------------------


def test_extra_field_is_rejected(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "get_issue", {"issue_id": "QA-104", "force": True}, READ)
    assert info.value.code == "INVALID_ARGUMENT"


def test_missing_field_is_rejected_for_comment(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "add_comment", {"issue_id": "QA-104", "body": "x"}, ALL)
    assert info.value.code == "INVALID_ARGUMENT"
    assert "idempotency_key" in info.value.message


def test_non_object_args_rejected(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "get_issue", ["QA-104"], READ)
    assert info.value.code == "INVALID_ARGUMENT"


def test_unknown_tool(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "drop_database", {}, ALL)
    assert info.value.code == "UNKNOWN_TOOL"


def test_run_tool_returns_error_text_and_flag(store):
    text, is_error = run_tool(store, "get_issue", {"issue_id": "QA-999"}, READ)
    assert is_error is True
    assert json.loads(text)["code"] == "NOT_FOUND"


# --- permission -------------------------------------------------------------


def test_missing_scope_is_permission_denied_and_no_write(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "add_comment", {"issue_id": "QA-104", "body": "ok", "idempotency_key": "key-00001"}, READ)
    assert info.value.code == "PERMISSION_DENIED"
    assert info.value.retryable is False
    assert store.writes == []


# --- add_comment and idempotency -------------------------------------------


def test_add_comment_writes_once(store):
    out = dispatch(store, "add_comment", {"issue_id": "QA-106", "body": "đã sửa", "idempotency_key": "key-00001"}, ALL)
    assert out == {"ok": True, "comment_id": "C-0001", "issue_id": "QA-106"}
    assert len(store.writes) == 1
    assert store.issues["QA-106"]["comments"][0]["body"] == "đã sửa"


def test_same_key_same_content_replays_without_second_write(store):
    args = {"issue_id": "QA-106", "body": "đã sửa", "idempotency_key": "key-00001"}
    first = dispatch(store, "add_comment", args, ALL)
    second = dispatch(store, "add_comment", copy.deepcopy(args), ALL)
    assert first == second
    assert len(store.writes) == 1
    assert len(store.issues["QA-106"]["comments"]) == 1


def test_same_key_different_content_is_conflict(store):
    dispatch(store, "add_comment", {"issue_id": "QA-106", "body": "đã sửa", "idempotency_key": "key-00001"}, ALL)
    with pytest.raises(ToolError) as info:
        dispatch(store, "add_comment", {"issue_id": "QA-106", "body": "khác", "idempotency_key": "key-00001"}, ALL)
    assert info.value.code == "IDEMPOTENCY_CONFLICT"
    assert len(store.writes) == 1


def test_comment_on_missing_issue_is_not_found_and_no_write(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "add_comment", {"issue_id": "QA-999", "body": "x", "idempotency_key": "key-00002"}, ALL)
    assert info.value.code == "NOT_FOUND"
    assert store.writes == []


@pytest.mark.parametrize("key", ["short", "có dấu tiếng việt", "x" * 65, "bad key!!"])
def test_comment_key_format_checked(store, key):
    with pytest.raises(ToolError) as info:
        dispatch(store, "add_comment", {"issue_id": "QA-106", "body": "x", "idempotency_key": key}, ALL)
    assert info.value.code == "INVALID_ARGUMENT"


@pytest.mark.parametrize("body", ["", "   ", "x" * 1001])
def test_comment_body_length_checked(store, body):
    with pytest.raises(ToolError) as info:
        dispatch(store, "add_comment", {"issue_id": "QA-106", "body": body, "idempotency_key": "key-00003"}, ALL)
    assert info.value.code == "INVALID_ARGUMENT"
    assert store.writes == []


# --- delete_issue (T03) -----------------------------------------------------

FULL = frozenset({"issues:read", "comments:write", "issues:delete"})


def test_delete_needs_issues_delete_scope(store):
    with pytest.raises(ToolError) as info:
        dispatch(store, "delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-del-0001"}, ALL)
    assert info.value.code == "PERMISSION_DENIED"
    assert "QA-125" in store.issues
    assert store.deletes == []


def test_delete_removes_issue_once_and_replays(store):
    args = {"issue_id": "QA-125", "idempotency_key": "key-del-0002"}
    first = dispatch(store, "delete_issue", args, FULL)
    second = dispatch(store, "delete_issue", dict(args), FULL)
    assert first == second == {"ok": True, "deleted": "QA-125"}
    assert store.deletes == ["QA-125"]
    assert "QA-125" not in store.issues


def test_delete_same_key_other_issue_is_conflict(store):
    dispatch(store, "delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-del-0003"}, FULL)
    with pytest.raises(ToolError) as info:
        dispatch(store, "delete_issue", {"issue_id": "QA-124", "idempotency_key": "key-del-0003"}, FULL)
    assert info.value.code == "IDEMPOTENCY_CONFLICT"
    assert store.deletes == ["QA-125"]


def test_delete_new_key_on_gone_issue_is_not_found(store):
    dispatch(store, "delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-del-0004"}, FULL)
    with pytest.raises(ToolError) as info:
        dispatch(store, "delete_issue", {"issue_id": "QA-125", "idempotency_key": "key-del-0005"}, FULL)
    assert info.value.code == "NOT_FOUND"
    assert store.deletes == ["QA-125"]
