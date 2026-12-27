# aim-training

Bài làm Rank 1 (Prompt & Skill), nằm trong [`rank1-prompt-skill/`](rank1-prompt-skill/). Skill chung: [`skill/ticket-triage`](rank1-prompt-skill/skill/ticket-triage/). Các bài nối tiếp nhau trên cùng một chủ đề: trợ lý xử lý ticket cho đội QA. Thư mục sau dùng lại và nâng cấp kết quả của thư mục trước.

| Thư mục | Nối tiếp từ | Việc làm trên chủ đề chung |
|---|---|---|
| [P01](rank1-prompt-skill/P01/) | | Prompt trích acceptance criteria từ ticket ra JSON |
| [P02](rank1-prompt-skill/P02/) | P01 | Thêm bước phân loại ticket/bug report bằng ví dụ, so sánh trên tập holdout |
| [P03](rank1-prompt-skill/P03/) | P01, P02 | Chống lệnh độc nằm trong nội dung ticket; bộ ca tấn công và validator |
| [S01](rank1-prompt-skill/S01/) | P01–P03 | Đóng gói luồng xử lý ticket thành skill (`SKILL.md`) |
| [S03](rank1-prompt-skill/S03/) | S01 | Bộ ca kiểm thử trước/sau khi có skill |
| [S04](rank1-prompt-skill/S04/) | S01, S03 | Viết lại mô tả để skill kích hoạt đúng, im lặng khi không liên quan |
| [S05](rank1-prompt-skill/S05/) | S01 | Thêm script và bảng quyền cho skill |
| [S06](rank1-prompt-skill/S06/) | S05 | Quy trình nhiều bước có vòng kiểm tra và sửa lỗi |
| [S07](rank1-prompt-skill/S07/) | S06 | Phiên bản, changelog và PR thay đổi skill |

Mỗi thư mục chứa bằng chứng của bài đó: prompt, dữ liệu test, kết quả chạy.

## Rank 2 (Tool & MCP)

Bài làm Rank 2 nằm trong thư mục `rank2-tool-mcp/`. Ba bài nối tiếp: bộ tool và host đánh giá chọn tool, MCP server cho tool, và mô hình đe doạ cùng kiểm tra quyền.

| Bài | Nội dung |
|---|---|
| [T01](rank2-tool-mcp/T01/) | Bộ tool (`tools.py`), host và bộ đo chọn tool trên bộ ca dev/test |
| [T02](rank2-tool-mcp/T02/) | MCP server (`server.py`) đưa tool ra cho client, kèm cấu hình mẫu |
| [T03](rank2-tool-mcp/T03/) | Mô hình đe doạ (`threat_model.md`), chính sách quyền và kiểm thử quyền |
