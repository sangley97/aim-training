# Log gọi tool (T01)

Nguồn: stream-json của `claude -p` chạy ngoài repo, nối vào MCP server `T02/server.py` (hồ sơ commenter). Log thô nằm ngoài repo, trong `C:/aim_eval/`. Trích nguyên văn `tool_use` và `tool_result` (chỉ cắt nội dung dài ở 300 ký tự). Không dùng API key, không dựng log.

Model trong các lượt này: claude-haiku-5-5 (từ sự kiện init của mỗi lượt).

## 1. Một lần gọi đúng

Nguồn: `C:/aim_eval/t02/logs/connect_run1.jsonl`. Prompt: "Trạng thái của QA-104 hiện thế nào?"

Lần chạy đầu tiên khi kết nối Claude Code với server, nguyên văn không chỉnh sửa.

```
[tool_use id=26v21xfA msg=1don9Vge] mcp__issues__get_issue {"issue_id": "QA-104"}
[tool_result tool_use_id=26v21xfA is_error=None] {"result":"{\"id\": \"QA-104\", \"title\": \"Xuất CSV thiếu cột ngày tạo\", \"status\": \"resolved\", \"severity\": \"nhe\", \"description\": \"File CSV xuất từ báo cáo đơn hàng không có cột ngày tạo.\", \"description_truncated\": false, \"comments\": []}"}
[kết thúc] subtype=success stop_reason=end_turn
```

## 2. Lỗi rồi model tự đổi cách gọi

Nguồn: `C:/aim_eval/probe/logs/err2.jsonl`. Prompt: "Cho mình xem QA-1040."

Model gọi get_issue với mã không có, nhận NOT_FOUND, rồi chuyển sang search_issues. Không có lỗi tham số (INVALID_ARGUMENT) nào xuất hiện trong năm lần thăm dò (err, err3, err4, par và err2 trong C:/aim_eval/probe); đường lỗi này được kiểm bằng test client giả.

```
[tool_use id=BYiCb5ZK msg=VRBwz24e] mcp__issues__get_issue {"issue_id": "QA-1040"}
[tool_result tool_use_id=BYiCb5ZK is_error=True] Error executing tool get_issue: {"code": "NOT_FOUND", "message": "Không có issue QA-1040.", "hint": "Dùng search_issues để tìm đúng mã.", "retryable": false}
[tool_use id=ipt9H9dD msg=U1M7VLVq] mcp__issues__search_issues {"query": "QA-1040", "status": null, "severity": null, "page_size": null, "cursor": null}
[tool_result tool_use_id=ipt9H9dD is_error=None] {"result":"{\"total\": 0, \"items\": [], \"next_cursor\": null}"}
[kết thúc] subtype=success stop_reason=end_turn
```

## 3. Một lượt gọi song song

Nguồn: `C:/aim_eval/probe/logs/par.jsonl`. Prompt: "Cho mình trạng thái của QA-102 và QA-117."

Hai lệnh gọi nằm trong cùng một message của model (cùng message id).

```
[tool_use id=ZJ2MDYVW msg=TJrDoeKp] mcp__issues__get_issue {"issue_id": "QA-102"}
[tool_result tool_use_id=ZJ2MDYVW is_error=None] {"result":"{\"id\": \"QA-102\", \"title\": \"Giỏ hàng không cập nhật tổng tiền khi đổi số lượng\", \"status\": \"in_progress\", \"severity\": \"trung_binh\", \"description\": \"Đổi số lượng sản phẩm trong giỏ, tổng tiền giữ nguyên đến khi tải lại trang.\", \"description_truncated\": false, \"comment...
[tool_use id=332MzwV7 msg=TJrDoeKp] mcp__issues__get_issue {"issue_id": "QA-117"}
[tool_result tool_use_id=332MzwV7 is_error=None] {"result":"{\"id\": \"QA-117\", \"title\": \"Phiên bị thoát khi mở nhiều tab\", \"status\": \"closed\", \"severity\": \"trung_binh\", \"description\": \"Đăng xuất ở một tab làm các tab khác báo lỗi mà không chuyển về trang đăng nhập.\", \"description_truncated\": false, \"comments\": []}"}
[kết thúc] subtype=success stop_reason=end_turn
```

