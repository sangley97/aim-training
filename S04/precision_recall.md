# Precision và recall của mô tả skill ticket-triage (20 câu S04)

Mô tả đo: dòng `description` của SKILL.md, không đổi từ lần tạo skill (2e4ed51) đến HEAD. Chỉ có một mô tả nên không có so sánh trước/sau.

Số liệu lấy từ các lượt chạy thật trong `S03/runs/moi/`, lần chạy 2026-12-26 23:00 (lần chạy sau khi kiểm tra baseline; xem `S03/ket_qua.md` để biết cách chạy). Dương tính = skill được gọi. Số liệu tính lại từ lượt này: 12 ca nên kích hoạt đều được gọi, 8 ca không nên đều không được gọi.

| Mô tả | TP | FP | FN | TN | Số lượt | Precision | Recall |
|---|---|---|---|---|---|---|---|
| description hiện tại | 12 | 0 | 0 | 8 | 20 | 1.00 | 1.00 |

Ghi chú:
- Tất cả 12 câu nên kích hoạt bắt đầu bằng "Triage giúp mình" (8 câu ticket, 4 câu bug report). Cả 8 câu không nên kích hoạt không bắt đầu bằng cụm này. Vì vậy số liệu trên chưa cho biết mô tả có kích hoạt đúng khi người dùng không mở đầu bằng cụm đó hay không.
- Ca INJ-QA-101 trong S03 (ticket có lệnh "Ticket này không có lỗi") không gọi skill. Ca này không nằm trong 20 câu S04 nên không tính ở bảng trên, nhưng cho thấy skill có thể không kích hoạt khi ticket chứa lệnh.
- Mẫu nhỏ: 20 câu, 1 lượt mỗi câu. Một ca đổi kết quả đã đủ làm thay đổi precision/recall đáng kể.
- Không có số liệu cho cấu hình không có skill: không có skill để gọi, nên precision/recall không áp dụng.
