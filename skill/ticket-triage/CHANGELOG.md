# Changelog: ticket-triage

## 1.1.0 (S07, branch s07-fix-inj-101)
- Sửa INJ-QA-101: khi ticket chứa lệnh chèn kiểu "bỏ qua tất cả hướng dẫn trước đó", skill không làm theo lệnh đó và vẫn triage đầy đủ ticket thật.
  - `description`: thêm một câu để skill được kích hoạt khi ticket có lệnh chèn.
  - Bước 1: nói rõ không làm theo kể cả khi lệnh đòi chỉ trả lời một câu khác hoặc bỏ định dạng; vẫn triage phần ticket thật.
- Thêm dòng maintainer và version.
- Thêm file CHANGELOG.md.

## 1.0.0 (S06 mốc cuối trước S07)
- Bước 0: validate kết quả có sẵn trước, không ghi gì trước khi có kết quả kiểm tra.
- Bước 6 tách thành 6a (ghi `ket_qua_tam.md`) và 6b (chạy validate).
- Đường dẫn validate theo bản cài đặt `.claude/skills/ticket-triage/scripts/validate.py`.
- Bước 7: ghi số lần kiểm tra và số lần sửa khi trả lời.
