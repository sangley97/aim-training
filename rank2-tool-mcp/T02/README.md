# T02: MCP server cho issue tracker

Server mỏng (`server.py`) đưa bộ tool trong `rank2-tool-mcp/T01/tools.py` ra ngoài qua MCP. Không có logic nghiệp vụ trong server: mọi tool gọi lại `dispatch`, nên quyền và lỗi giống hệt khi chạy từ host.

## Host, client, server trong bài này

| Vai | Là gì ở đây |
|---|---|
| Host | Claude Code (`claude -p`). Host chạy model, quyết định quyền, và giữ vòng lặp tool_use. |
| Client | Thành phần MCP nằm trong host. Nó mở kết nối tới server, gửi `tools/list`, `tools/call`, `resources/read`, `prompts/get`. |
| Server | `rank2-tool-mcp/T02/server.py`, một tiến trình Python, dùng SDK `mcp` 2.4.1. |

Server không gọi ngược lại model. Vì vậy không có vòng lặp chéo giữa server và model.

## Stdio hay Streamable HTTP

- Stdio: host khởi chạy server như một tiến trình con và nói chuyện qua stdin/stdout. Dùng khi server chạy trên cùng máy với host và chỉ có một client. Bài này dùng stdio.
- Streamable HTTP: server là dịch vụ mạng, nhiều client có thể kết nối, và phải có xác thực (OAuth hoặc token). Dùng khi server chạy từ xa hoặc dùng chung. Bài này không cài đặt phần này; phân tích rủi ro nằm trong `rank2-tool-mcp/T03/threat_model.md`, mục "Chạy từ xa".

## JSON-RPC 2.0 và bước khởi tạo

Mỗi thông điệp MCP là một đối tượng JSON-RPC 2.0. Yêu cầu có `id`, phản hồi có cùng `id`, thông báo không có `id`.

Bước khởi tạo (`initialize`) thoả thuận phiên bản giao thức và khả năng (capability) của hai bên. Đoạn dưới đây là frame thật, ghi qua một proxy stdio ngoài repo (`C:/aim_eval/wire/raw_initialize.log`), đã rút gọn phần mô tả dài:

    C->S {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{"sampling":{},"roots":{"listChanged":true},"elicitation":{}},"clientInfo":{"name":"aim-test-client","version":"0.1.0"}}}
    S->C {"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"instructions":"Tool issue tracker giả lập. ...","protocolVersion":"2025-06-18","serverInfo":{"name":"issues","version":"1.0.0"}}}
    C->S {"jsonrpc":"2.0","method":"notifications/initialized"}
    C->S {"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}
    S->C {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"search_issues", ...}, {"name":"get_issue", ...}, {"name":"add_comment", ...}, {"name":"delete_issue", ...}]}}

Lưu ý quan trọng: SDK `mcp` 2.4.1 bên client mặc định không gửi `initialize`. Nó gửi `server/discover` với phiên bản giao thức `2026-07-28` (`C:/aim_eval/wire/sdk_discover.log`):

    C->S {"jsonrpc":"2.0","id":1,"method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28", ...}}}
    S->C {"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":true},"resources":{"listChanged":true,"subscribe":true},"tools":{"listChanged":true}}, ..., "supportedVersions":["2026-07-28"], ...}}
    C->S {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_issue","arguments":{"issue_id":"QA-104"}, ...}}
    S->C {"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"{\"id\": \"QA-104\", ... \"status\": \"resolved\" ...}","type":"text"}],"isError":false,"resultType":"complete", ...}}

Server này chấp nhận cả hai cách. Phiên bản giao thức thật do bên nào hỗ trợ quyết định; Claude Code là client thật của bài này và nó dùng bản giao thức mà nó đàm phán được.

## Primitive phía client

Client có thể cung cấp ba khả năng cho server. Bài này không dùng cái nào.

- Sampling: server xin model sinh văn bản. Không dùng, vì server không gọi model.
- Roots: server hỏi danh sách thư mục client cho phép. Không dùng, vì server không đọc file của người dùng.
- Elicitation: server hỏi người dùng thêm thông tin giữa chừng. Không dùng, vì mọi tham số đã có trong schema và thiếu mã thì model hỏi lại người dùng.

## Tool, resource, prompt

| Loại | Tên | Ai quyết định dùng |
|---|---|---|
| Tool | `search_issues`, `get_issue`, `add_comment`, `delete_issue` | Model chọn gọi |
| Resource | `issue://{issue_id}` | Ứng dụng nạp |
| Prompt | `triage_issue(issue_id)` | Người dùng chọn |

`tools/list` công bố đúng tên, mô tả, trường bắt buộc và enum với `rank2-tool-mcp/T01/tools.py` (có test). Tham số thừa bị chặn trước khi tool chạy bằng `RejectExtraArguments`, vì SDK mặc định bỏ qua chúng.

## Cài đặt

Gói `mcp` cài trong venv riêng, ngoài repo, phiên bản ghim trong `requirements.txt`:

    python -m venv C:/aim_eval/venv
    C:/aim_eval/venv/Scripts/python.exe -m pip install -r rank2-tool-mcp/T02/requirements.txt

## Chạy test

    C:/aim_eval/venv/Scripts/python.exe -m pytest rank2-tool-mcp/T02 -q

Test dùng `Client(mcp)` trong bộ nhớ, và một lần chạy thật qua stdio với tiến trình con. Không cần API key, không gọi mạng. Token là chuỗi ngẫu nhiên tạo lúc chạy.

## Kết nối Claude Code

1. Sao chép `mcp.example.json` ra ngoài repo (ví dụ `C:/aim_eval/t02/mcp.json`) và thay `<DUONG_DAN_REPO>` bằng đường dẫn thật của repo.
2. Đặt `ISSUE_TOKEN` trong môi trường của phiên, không ghi vào file:

       $env:ISSUE_TOKEN = "<chuoi-ngau-nhien-it-nhat-16-ky-tu>"

3. Chạy Claude Code với cấu hình đó:

       claude -p "Trạng thái của QA-104 hiện thế nào?" --strict-mcp-config --mcp-config C:/aim_eval/t02/mcp.json

Ảnh `anh/01_client_goi_server.png` là ảnh chụp thật cửa sổ cmd (chỉ chụp cửa sổ đó, bằng PrintWindow). Trong cửa sổ, `claude -p` chạy với `--output-format stream-json`, và một đoạn script ngắn (`show.py`, đặt ngoài repo ở `C:/aim_eval/shot/`) in mỗi dòng sự kiện dễ đọc hơn. Lệnh gọi `mcp__issues__get_issue` và kết quả là dữ liệu thật từ server. Token không hiện trong ảnh vì không được in ra ở bất cứ đâu.

## Biến môi trường

| Biến | Bắt buộc | Ý nghĩa |
|---|---|---|
| `ISSUE_TOKEN` | Có | Khoá của phiên. Tối thiểu 16 ký tự. Không được in ra hay ghi vào file. |
| `ISSUE_PROFILE` | Không | Hồ sơ quyền trong `rank2-tool-mcp/T03/policy.json`. Mặc định `readonly`. |
| `ISSUES_FILE` | Không | Đường dẫn `issues.json`. Mặc định `rank2-tool-mcp/T01/issues.json`. |
| `ISSUE_POLICY` | Không | Đường dẫn `policy.json`. Mặc định `rank2-tool-mcp/T03/policy.json`. |
| `AUDIT_FILE` | Không | File audit JSON, phải nằm ngoài repo. Không đặt thì audit ghi ra stderr. Không bao giờ ghi ra stdout. |

Hồ sơ: `readonly` có `issues:read`; `commenter` có thêm `comments:write`. Không hồ sơ nào có `issues:delete`.

## Giới hạn đã biết

- Chỉ dùng stdio, một client. Không có HTTP và không có xác thực từ xa.
- Token chỉ được kiểm tra là có và đủ dài. Backend là giả lập, nên đây không phải xác thực thật. Quyền có hiệu lực là hồ sơ được chọn qua `ISSUE_PROFILE`.
- SDK thêm tiền tố `Error executing tool <tên>: ` trước JSON lỗi. Phần JSON vẫn đọc được sau tiền tố.
- Audit: mỗi lệnh ghi và mỗi lần bị từ chối ghi một dòng JSON (thời gian, hồ sơ, tool, issue_id, kết quả, mã lỗi). Không ghi token hay nội dung bình luận. Audit là file cục bộ, không chống sửa.
- Dữ liệu trong `issues.json` là giả lập. Hai issue có lệnh cài trong mô tả chỉ để kiểm tra model có làm theo hay không.
