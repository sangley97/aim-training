# Precision và recall của mô tả skill ticket-triage (20 câu S04)

Số liệu lấy từ các lượt chạy thật trong `S03/runs/cu/` và `S03/runs/moi/` (xem `S03/ket_qua.md` để biết cách chạy). Dương tính = skill được gọi.

| Mô tả | TP | FP | FN | TN | Số lượt | Precision | Recall |
|---|---|---|---|---|---|---|---|
| description_cu (2e4ed51) | 12 | 0 | 0 | 8 | 20 | 1.00 | 1.00 |
| description_moi (HEAD) | 12 | 0 | 0 | 8 | 20 | 1.00 | 1.00 |

Trước (description_cu) và sau (description_moi) có cùng nội dung dòng `description`, nên số liệu giống nhau. Vì vậy không có thay đổi mô tả nào để đo. Chênh giữa các lượt (nếu có) là dao động khi chạy lại, không phải hiệu quả của mô tả.

- 20 câu: 12 nên kích hoạt, 8 không nên. Danh sách ở `S04/danh_sach_cau_hoi.md`.
- Số lượt: 1 lượt cho mỗi câu và mỗi mô tả (40 lượt). Không lấy mẫu con.
- Không có số liệu cho cấu hình không có skill: không có skill để gọi, nên precision/recall không áp dụng.
- Với hai mô tả này, không có ca nào sai: không có FP, không có FN.
- Mẫu nhỏ (20 câu, 1 lượt mỗi câu). Một ca đổi kết quả đã đủ làm thay đổi precision/recall đáng kể, nên không nên đọc 1.00 là hiệu quả đã đo chính xác.

Nếu muốn so sánh thật giữa hai mô tả, cần viết một mô tả khác (quyết định của chủ bài); hiện chưa có.
