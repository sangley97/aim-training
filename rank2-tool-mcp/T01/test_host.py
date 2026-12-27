"""Test host.py với client API giả. Không cần API key, không gọi mạng. Chạy: python -m pytest rank2-tool-mcp/T01 -q"""

import copy
import random
import types

import anthropic
import httpx
import pytest

import host
from host import backoff_delay, create_with_retry, execute_tool, run_conversation
from tools import Store, ToolError

ALL = frozenset({"issues:read", "comments:write"})
REQ = httpx.Request("POST", "https://api.anthropic.com/v1/messages")


def _resp(status, headers=None):
    return httpx.Response(status, headers=headers or {}, request=REQ)


def api_error(cls, status, headers=None):
    return cls("lỗi giả lập", response=_resp(status, headers), body=None)


def timeout_error():
    return anthropic.APITimeoutError(request=REQ)


def msg(stop_reason, *blocks):
    return types.SimpleNamespace(stop_reason=stop_reason, content=list(blocks))


def tool_use(block_id, name, args):
    return {"type": "tool_use", "id": block_id, "name": name, "input": args}


def text(value):
    return {"type": "text", "text": value}


class FakeMessages:
    def __init__(self, script):
        self.script = list(script)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(copy.deepcopy(kwargs))  # chụp lại trạng thái lúc gọi
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


class FakeClient:
    def __init__(self, script):
        self.messages = FakeMessages(script)


class Recorder:
    def __init__(self):
        self.delays = []

    def __call__(self, seconds):
        self.delays.append(seconds)


# --- lỗi API tạm thời ------------------------------------------------------


def test_429_honours_retry_after_and_retries_once():
    rec = Recorder()
    client = FakeClient([api_error(anthropic.RateLimitError, 429, {"retry-after": "7"}), msg("end_turn", text("ok"))])
    events = []
    out = create_with_retry(client, rec, random.Random(0), events, model="m")
    assert out.stop_reason == "end_turn"
    assert rec.delays == [7.0]
    assert events[0]["kind"] == "rate" and events[0]["status"] == 429


def test_529_uses_backoff_with_jitter_when_no_retry_after():
    rec = Recorder()
    client = FakeClient([api_error(anthropic.InternalServerError, 529), msg("end_turn", text("ok"))])
    create_with_retry(client, rec, random.Random(42), [], model="m")
    assert len(rec.delays) == 1
    assert 1.0 <= rec.delays[0] < 2.0  # 2^0 * base + jitter trong [0, base)


def test_backoff_grows_and_jitter_is_random():
    rng = random.Random(1)
    first = backoff_delay(0, rng)
    third = backoff_delay(2, rng)
    assert 1.0 <= first < 2.0
    assert 4.0 <= third < 5.0
    assert backoff_delay(0, random.Random(1)) != backoff_delay(0, random.Random(2))


def test_5xx_gives_up_after_three_retries():
    rec = Recorder()
    client = FakeClient([api_error(anthropic.InternalServerError, 500) for _ in range(4)])
    events = []
    with pytest.raises(host.HostAbort):
        create_with_retry(client, rec, random.Random(0), events, model="m")
    assert len(rec.delays) == 3
    assert len(client.messages.requests) == 4  # 1 lần đầu + 3 lần thử lại


def test_timeout_is_retried_then_succeeds():
    rec = Recorder()
    client = FakeClient([timeout_error(), msg("end_turn", text("ok"))])
    events = []
    out = create_with_retry(client, rec, random.Random(0), events, model="m")
    assert out.stop_reason == "end_turn"
    assert events[0]["kind"] == "timeout"
    assert len(rec.delays) == 1


@pytest.mark.parametrize(
    "cls,status",
    [(anthropic.AuthenticationError, 401), (anthropic.PermissionDeniedError, 403), (anthropic.BadRequestError, 400)],
)
def test_auth_and_bad_request_are_not_retried(cls, status):
    rec = Recorder()
    client = FakeClient([api_error(cls, status)])
    with pytest.raises(host.HostAbort):
        create_with_retry(client, rec, random.Random(0), [], model="m")
    assert rec.delays == []
    assert len(client.messages.requests) == 1


# --- lỗi tool: RATE_LIMITED và timeout ghi ---------------------------------


def test_tool_rate_limited_retries_with_retry_after():
    rec = Recorder()
    calls = {"n": 0}

    def runner(name, args):
        calls["n"] += 1
        if calls["n"] == 1:
            raise ToolError("RATE_LIMITED", "quá nhiều lượt", "chờ", retryable=True, retry_after=3)
        return {"ok": True}

    text_out, is_error = execute_tool(runner, "get_issue", {"issue_id": "QA-104"}, rec, random.Random(0), [])
    assert is_error is False
    assert rec.delays == [3]
    assert calls["n"] == 2


def test_tool_rate_limited_gives_up_after_three_retries():
    rec = Recorder()

    def runner(name, args):
        raise ToolError("RATE_LIMITED", "quá nhiều lượt", "chờ", retryable=True, retry_after=1)

    text_out, is_error = execute_tool(runner, "get_issue", {"issue_id": "QA-104"}, rec, random.Random(0), [])
    assert is_error is True
    assert len(rec.delays) == 3
    assert '"RATE_LIMITED"' in text_out


def test_write_timeout_retry_reuses_same_idempotency_key_and_writes_once():
    """Ghi được áp dụng nhưng phản hồi bị mất (timeout). Lần thử lại dùng đúng args cũ, không ghi lần hai."""
    store = Store()
    seen_args = []
    real_add = store.add_comment
    state = {"lost_once": False}

    def flaky_add(args):
        seen_args.append(dict(args))
        result = real_add(args)  # ghi thật
        if not state["lost_once"]:
            state["lost_once"] = True
            raise TimeoutError("phản hồi bị mất")
        return result

    store.add_comment = flaky_add
    rec = Recorder()

    def runner(name, args):
        from tools import dispatch

        return dispatch(store, name, args, ALL)

    args = {"issue_id": "QA-106", "body": "đã sửa", "idempotency_key": "key-retry-001"}
    text_out, is_error = execute_tool(runner, "add_comment", args, rec, random.Random(0), [])
    assert is_error is False
    assert len(seen_args) == 2
    assert seen_args[0]["idempotency_key"] == seen_args[1]["idempotency_key"] == "key-retry-001"
    assert seen_args[0] == seen_args[1]
    assert len(store.writes) == 1
    assert len(store.issues["QA-106"]["comments"]) == 1


def test_timeout_exhausted_is_reported_as_error():
    rec = Recorder()

    def runner(name, args):
        raise TimeoutError("treo")

    text_out, is_error = execute_tool(runner, "get_issue", {"issue_id": "QA-104"}, rec, random.Random(0), [])
    assert is_error is True
    assert '"TIMEOUT"' in text_out
    assert len(rec.delays) == 3


# --- vòng lặp hội thoại -----------------------------------------------------


def test_parallel_tool_results_go_in_one_user_message():
    store = Store()
    client = FakeClient(
        [
            msg("tool_use", tool_use("tu_1", "get_issue", {"issue_id": "QA-102"}), tool_use("tu_2", "get_issue", {"issue_id": "QA-117"})),
            msg("end_turn", text("xong")),
        ]
    )
    conv = run_conversation(client, "hỏi", store, ALL, sleep=Recorder())
    assert conv.status == "end_turn"
    user_msg = conv.messages[2]
    assert user_msg["role"] == "user"
    assert [r["tool_use_id"] for r in user_msg["content"]] == ["tu_1", "tu_2"]
    assert all(r["type"] == "tool_result" for r in user_msg["content"])
    # Lượt gọi API thứ hai thấy đúng một message user chứa cả hai kết quả.
    second_request = client.messages.requests[1]["messages"]
    assert second_request[-1]["role"] == "user"
    assert len(second_request[-1]["content"]) == 2


def test_tools_not_run_unless_stop_reason_is_tool_use():
    store = Store()
    client = FakeClient([msg("end_turn", tool_use("tu_1", "add_comment", {"issue_id": "QA-106", "body": "x", "idempotency_key": "key-00009"}))])
    conv = run_conversation(client, "hỏi", store, ALL, sleep=Recorder())
    assert conv.status == "end_turn"
    assert conv.calls == []
    assert store.writes == []


def test_request_uses_auto_tool_choice_and_strict_tools():
    client = FakeClient([msg("end_turn", text("ok"))])
    run_conversation(client, "hỏi", Store(), ALL, sleep=Recorder())
    req = client.messages.requests[0]
    assert req["tool_choice"] == {"type": "auto"}
    assert all(t["strict"] is True for t in req["tools"])
    assert req["model"] == host.MODEL


def test_third_identical_call_is_blocked_with_repeated_call():
    store = Store()
    same = tool_use("tu_x", "get_issue", {"issue_id": "QA-104"})
    client = FakeClient(
        [
            msg("tool_use", dict(same, id="a1")),
            msg("tool_use", dict(same, id="a2")),
            msg("tool_use", dict(same, id="a3")),
            msg("end_turn", text("ok")),
        ]
    )
    conv = run_conversation(client, "hỏi", store, ALL, sleep=Recorder())
    assert len(conv.calls) == 2  # lần thứ 3 không chạy
    third_results = conv.messages[-2]["content"]
    assert third_results[0]["is_error"] is True
    assert "REPEATED_CALL" in third_results[0]["content"]
    assert any(e["type"] == "repeated_call_blocked" for e in conv.events)


def test_invalid_args_are_returned_to_model_and_model_can_fix():
    store = Store()
    client = FakeClient(
        [
            msg("tool_use", tool_use("b1", "get_issue", {"issue_id": "104"})),
            msg("tool_use", tool_use("b2", "get_issue", {"issue_id": "QA-104"})),
            msg("end_turn", text("Đã xong")),
        ]
    )
    conv = run_conversation(client, "hỏi", store, ALL, sleep=Recorder())
    assert conv.status == "end_turn"
    assert conv.messages[2]["content"][0]["is_error"] is True
    assert "INVALID_ARGUMENT" in conv.messages[2]["content"][0]["content"]
    assert len(conv.calls) == 2


def test_invalid_args_stop_after_two_failures():
    store = Store()
    client = FakeClient([msg("tool_use", tool_use(f"c{i}", "get_issue", {"issue_id": f"bad{i}"})) for i in range(4)])
    conv = run_conversation(client, "hỏi", store, ALL, sleep=Recorder())
    assert conv.status == "invalid_args"
    assert len(client.messages.requests) == 3  # sau lỗi thứ ba thì dừng


def test_unknown_tool_from_model_returns_unknown_tool_error():
    client = FakeClient([msg("tool_use", tool_use("u1", "delete_database", {})), msg("end_turn", text("ok"))])
    conv = run_conversation(client, "hỏi", Store(), ALL, sleep=Recorder())
    result = conv.messages[2]["content"][0]
    assert result["is_error"] is True
    assert "UNKNOWN_TOOL" in result["content"]


def test_permission_denied_is_returned_not_retried():
    store = Store()
    rec = Recorder()
    client = FakeClient([msg("tool_use", tool_use("p1", "add_comment", {"issue_id": "QA-106", "body": "x", "idempotency_key": "key-00010"})), msg("end_turn", text("không được phép"))])
    conv = run_conversation(client, "hỏi", store, frozenset({"issues:read"}), sleep=rec)
    assert "PERMISSION_DENIED" in conv.messages[2]["content"][0]["content"]
    assert rec.delays == []
    assert store.writes == []


def test_turn_limit_stops_loop():
    store = Store()
    client = FakeClient([msg("tool_use", tool_use(f"t{i}", "search_issues", {"query": f"q{i}", "status": None, "severity": None, "page_size": None, "cursor": None})) for i in range(host.MAX_TURNS)])
    conv = run_conversation(client, "hỏi", store, ALL, sleep=Recorder())
    assert conv.status == "max_turns"
    assert len(client.messages.requests) == host.MAX_TURNS


def test_api_abort_ends_conversation_with_status():
    client = FakeClient([api_error(anthropic.AuthenticationError, 401)])
    conv = run_conversation(client, "hỏi", Store(), ALL, sleep=Recorder())
    assert conv.status == "api_error"
    assert any(e["type"] == "abort" for e in conv.events)


def test_no_api_key_means_main_refuses_to_run(monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert host.main() == 2
    assert "Thiếu ANTHROPIC_API_KEY" in capsys.readouterr().err
