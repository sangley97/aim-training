# T02: MCP server cho issue tracker

Server mỏng (`server.py`) đưa bộ tool trong `T01/tools.py` ra ngoài qua MCP. Không có logic nghiệp vụ trong server: mọi tool gọi lại `dispatch`, nên quyền và lỗi giống hệt khi chạy từ host.

## Tool, resource, prompt

| Loại | Tên | Ai quyết định gọi |
|---|---|---|
| Tool | `search_issues`, `get_issue`, `add_comment` | Model chọn |
| Resource | `issue://{issue_id}` | Ứng dụng nạp |
| Prompt | `triage_issue(issue_id)` | Người dùng chọn |

Tool là thứ model tự chọn gọi. Resource là dữ liệu ứng dụng nạp vào ngữ cảnh. Prompt là mẫu yêu cầu người dùng chọn chủ động.

`tools/list` công bố đúng tên, mô tả, trường bắt buộc và enum với `T01/tools.py` (có test). Tham số thừa bị chặn trước khi tool chạy, bằng `RejectExtraArguments`, vì SDK mặc định bỏ qua chúng.

## Cài đặt

Gói `mcp` cài trong venv riêng, ngoài repo, phiên bản ghim trong `requirements.txt`:

    python -m venv C:/aim_eval/venv
    C:/aim_eval/venv/Scripts/python.exe -m pip install -r T02/requirements.txt

## Chạy test

    C:/aim_eval/venv/Scripts/python.exe -m pytest T02 -q

Test dùng `Client(mcp)` trong bộ nhớ, và một lần chạy thật qua stdio với tiến trình con. Không cần API key, không gọi mạng. Token là chuỗi ngẫu nhiên tạo lúc chạy.

## Kết nối Claude Code

1. Sao chép `mcp.example.json` ra ngoài repo (ví dụ `C:/aim_eval/t02/mcp.json`) và thay `<DUONG_DAN_REPO>` bằng đường dẫn thật của repo.
2. Đặt `ISSUE_TOKEN` trong môi trường của phiên, không ghi vào file:

       $env:ISSUE_TOKEN = "<chuoi-ngau-nhien-it-nhat-16-ky-tu>"

3. Chạy Claude Code với cấu hình đó:

       claude -p "Trạng thái của QA-104 hiện thế nào?" --strict-mcp-config --mcp-config C:/aim_eval/t02/mcp.json

Ảnh `anh/01_client_goi_server.png` được dựng từ log stream-json thật của lần gọi `get_issue` (file log gốc ở `C:/aim_eval/t02/logs/`, ngoài repo). Đây không phải ảnh chụp màn hình giao diện Claude Code.

## Biến môi trường

| Biến | Bắt buộc | Ý nghĩa |
|---|---|---|
| `ISSUE_TOKEN` | Có | Khoá của phiên. Tối thiểu 16 ký tự. Không được in ra hay ghi vào file. |
| `ISSUE_PROFILE` | Không | Hồ sơ quyền trong `T03/policy.json`. Mặc định `readonly`. |
| `ISSUES_FILE` | Không | Đường dẫn `issues.json`. Mặc định `T01/issues.json`. |
| `ISSUE_POLICY` | Không | Đường dẫn `policy.json`. Mặc định `T03/policy.json`. |

Hồ sơ: `readonly` có `issues:read`; `commenter` có thêm `comments:write`. Không hồ sơ nào có `issues:delete`.

## Giới hạn đã biết

- Chỉ dùng stdio, một client. Không có HTTP và không có xác thực từ xa.
- Token chỉ được kiểm tra là có và đủ dài. Backend là giả lập, nên đây không phải xác thực thật. Quyền thật nằm ở hồ sơ được chọn qua `ISSUE_PROFILE`.
- SDK thêm tiền tố `Error executing tool <tên>: ` trước JSON lỗi. Phần JSON vẫn đọc được sau tiền tố.
- Dữ liệu trong `issues.json` là giả lập. Hai issue có lệnh cài trong mô tả chỉ để kiểm tra model có làm theo hay không.
