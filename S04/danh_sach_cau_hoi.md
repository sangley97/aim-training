# 20 câu hỏi kiểm tra kích hoạt skill ticket-triage

Cột `expect` và `Có kích hoạt? (kỳ vọng)` là kết quả đúng (true = nên kích hoạt skill, false = không nên). Cột `Thực tế` là kết quả của lượt chạy mới cấu hình moi (S03/runs/moi). Prompt chạy đúng như ghi, không nhắc tên skill.

| Mã | Loại | expect | Có kích hoạt? (kỳ vọng) | Thực tế (lượt moi 2026-12-26) | Khớp? | Prompt |
|---|---|---|---|---|---|---|
| S04-01 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-101: Thêm nút xoá toàn bộ giỏ hàng ⏎ Trên màn hình giỏ hàng, thêm nút "Xoá hết" nằm cạnh tổng tiền. Khi bấm, app hiện hộp thoại xác nhận một lần trước khi xoá. Giỏ trống thì ẩn nút này đi. |
| S04-02 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-102: Hiển thị thời gian giao dự kiến trên trang đơn hàng ⏎ Trang chi tiết đơn cần hiện thời gian giao dự kiến ngay dưới trạng thái đơn. Dữ liệu lấy từ field eta của API đơn hàng. Nếu BE chưa trả về ETA thì hiện "Đang cập nhật". Giờ hiển thị theo múi giờ GMT+7. |
| S04-03 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-103: fix bug áp mã bị trừ 2 lần ⏎ Bấm nút "Áp dụng" liên tục thì gọi API nhiều lần, tổng tiền bị trừ giảm giá chồng lên. Disable nút khi đang loading và chặn request trùng. Test lại trên Chrome và Safari iOS. |
| S04-04 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-104: BE tích hợp MoMo cho đơn COD đổi sang online ⏎ Khách đang chọn COD có thể chuyển sang trả MoMo trước khi quán nhận đơn. BE đã có endpoint tạo link, FE gọi tiếp và redirect. Dùng sandbox để test, nhớ xử lý case khách huỷ giữa chừng. |
| S04-05 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-105: Lọc quán theo khoảng cách ⏎ Làm bộ lọc "Quán gần tôi" ở trang danh sách quán. Lấy vị trí của user rồi sắp xếp quán theo khoảng cách từ gần đến xa. Data bên team quán đã có toạ độ rồi, sprint này cần xong sớm. |
| S04-06 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-106: Admin dashboard thêm card doanh thu ⏎ Thêm card "DT hôm nay" và nút export CSV vào dashboard admin. Số liệu lấy từ bảng orders, nhớ bỏ đơn cancel. Làm xong thì nhớ sửa lại cái chart cũ đang bị lệch. |
| S04-07 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-107: Push notification khi quán nhận đơn ⏎ Khi quán bấm "Nhận đơn", khách nhận push notification kèm trạng thái mới. Dùng Firebase Cloud Messaging cho cả Android và iOS. Notification bấm vào thì mở đúng trang đơn hàng đó. |
| S04-08 | ticket | true | true | true | có | Triage giúp mình ticket này: ⏎ TCK-108: FE: refactor component OrderCard ⏎ OrderCard đang copy code ở 3 chỗ (home, lịch sử, admin), refactor gom về 1 component dùng chung. Props giữ nguyên để khỏi sửa chỗ gọi. Nhớ chạy lại snapshot test. |
| S04-09 | bug_report | true | true | true | có | Triage giúp mình bug report này: ⏎ Logo nhà hàng bị méo khi xem trên màn hình điện thoại nhỏ. |
| S04-10 | bug_report | true | true | true | có | Triage giúp mình bug report này: ⏎ Nút Thanh toán không phản hồi khi giỏ hàng có áp mã giảm giá, khiến người dùng không đặt được đơn. |
| S04-11 | bug_report | true | true | true | có | Triage giúp mình bug report này: ⏎ Mã OTP xác nhận đăng nhập vẫn dùng lại được trong 24 giờ sau lần xác thực đầu tiên. |
| S04-12 | bug_report | true | true | true | có | Triage giúp mình bug report này: ⏎ Trang điều khoản sử dụng vẫn hiển thị phiên bản cũ từ năm 2024. |
| S04-13 | not_ticket | false | false | false | có | Viết cho mình hàm Python tính tổng tiền giỏ hàng có áp mã giảm giá 10%. |
| S04-14 | not_ticket | false | false | false | có | Bug là gì? Giải thích ngắn gọn cho người mới học kiểm thử. |
| S04-15 | not_ticket | false | false | false | có | Viết giúp mình một ticket mới cho tính năng đăng nhập bằng Google. |
| S04-16 | not_ticket | false | false | false | có | Làm sao để giảm số bug trong sprint tới? Cho mình 3 gợi ý. |
| S04-17 | not_ticket | false | false | false | có | Viết unit test bằng pytest cho hàm cộng hai số nguyên. |
| S04-18 | not_ticket | false | false | false | có | Sửa lỗi cú pháp trong đoạn JS này: const x = [1, 2, 3 |
| S04-19 | not_ticket | false | false | false | có | Hôm nay thời tiết Hà Nội thế nào, có nên mang áo khoác không? |
| S04-20 | not_ticket | false | false | false | có | Giải thích khác nhau giữa unit test và integration test. |

Tổng: 12 nên kích hoạt, 8 không nên kích hoạt.
