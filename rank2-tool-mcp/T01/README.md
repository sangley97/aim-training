# T01: tool, host và đo độ chính xác

## Chu trình tool_use -> tool_result

1. Host gửi `messages` cùng `tools` (mỗi tool có `strict: true`).
2. Model trả về `content` có một hoặc nhiều khối `tool_use` (id, tên, input), và `stop_reason: "tool_use"`.
3. Host chỉ chạy tool khi `stop_reason == "tool_use"`. Với mỗi khối `tool_use`, host gọi `dispatch` của `tools.py`, rồi tạo `tool_result` có cùng `tool_use_id`. Lỗi cũng là `tool_result` với `is_error: true`.
4. Mọi `tool_result` của một lượt nằm trong đúng một message `user` kế tiếp. API yêu cầu như vậy, và nếu thiếu kết quả của một lệnh gọi thì lượt sau bị từ chối.
5. Model đọc kết quả và hoặc gọi tiếp, hoặc trả lời với `stop_reason: "end_turn"`. Host giới hạn 8 lượt.

## Bốn kiểu `tool_choice`

| Kiểu | Nghĩa | Vì sao không chọn ở đây |
|---|---|---|
| `auto` | Model tự quyết: gọi tool hoặc trả lời bằng chữ | Dùng. Bộ câu có 5 câu không cần tool, nên không được ép gọi |
| `any` | Bắt buộc gọi một tool nào đó | Ép gọi tool ở câu không cần tool và câu thiếu mã issue |
| `tool` | Bắt buộc gọi đúng một tool được chỉ định | Không cho phép hai việc độc lập (cần hai lệnh gọi) |
| `none` | Cấm gọi tool | Tắt hẳn khả năng tra cứu và ghi |

`host.py` gửi `tool_choice: {"type": "auto"}`. `test_host.py::test_request_uses_auto_tool_choice_and_strict_tools` kiểm tra điều này và kiểm tra mọi tool có `strict: true`.

## Bằng chứng

- `log_goi.md`: một lần gọi đúng, một lần lỗi rồi model đổi cách gọi, một lượt gọi song song. Lấy từ `claude -p` qua MCP server, nguyên văn, có ghi nguồn.
- `ket_qua.md`: đo 30 câu test, mỗi câu 3 lần, qua `claude -p`. Mã đo: `run_eval.py`.
- `test_tools.py`, `test_host.py`: chạy bằng `python -m pytest rank2-tool-mcp/T01 -q`, không cần API key.

## Chưa làm

Chạy thật `host.py` với Messages API cần API key. Chủ repo đã quyết không dùng key, nên phần này chỉ có test với client giả. DoD 5 và 7 ghi là chưa chạy thật.
