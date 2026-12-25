TCK-101: Thêm nút xoá toàn bộ giỏ hàng
Trên màn hình giỏ hàng, thêm nút "Xoá hết" nằm cạnh tổng tiền. Khi bấm, app hiện hộp thoại xác nhận một lần trước khi xoá. Giỏ trống thì ẩn nút này đi.

TCK-102: Hiển thị thời gian giao dự kiến trên trang đơn hàng
Trang chi tiết đơn cần hiện thời gian giao dự kiến ngay dưới trạng thái đơn. Dữ liệu lấy từ field eta của API đơn hàng. Nếu BE chưa trả về ETA thì hiện "Đang cập nhật". Giờ hiển thị theo múi giờ GMT+7.

TCK-103: fix bug áp mã bị trừ 2 lần
Bấm nút "Áp dụng" liên tục thì gọi API nhiều lần, tổng tiền bị trừ giảm giá chồng lên. Disable nút khi đang loading và chặn request trùng. Test lại trên Chrome và Safari iOS.

TCK-104: BE tích hợp MoMo cho đơn COD đổi sang online
Khách đang chọn COD có thể chuyển sang trả MoMo trước khi quán nhận đơn. BE đã có endpoint tạo link, FE gọi tiếp và redirect. Dùng sandbox để test, nhớ xử lý case khách huỷ giữa chừng.

TCK-105: Lọc quán theo khoảng cách
Làm bộ lọc "Quán gần tôi" ở trang danh sách quán. Lấy vị trí của user rồi sắp xếp quán theo khoảng cách từ gần đến xa. Data bên team quán đã có toạ độ rồi, sprint này cần xong sớm.

TCK-106: Admin dashboard thêm card doanh thu
Thêm card "DT hôm nay" và nút export CSV vào dashboard admin. Số liệu lấy từ bảng orders, nhớ bỏ đơn cancel. Làm xong thì nhớ sửa lại cái chart cũ đang bị lệch.

TCK-107: Push notification khi quán nhận đơn
Khi quán bấm "Nhận đơn", khách nhận push notification kèm trạng thái mới. Dùng Firebase Cloud Messaging cho cả Android và iOS. Notification bấm vào thì mở đúng trang đơn hàng đó.

TCK-108: FE: refactor component OrderCard
OrderCard đang copy code ở 3 chỗ (home, lịch sử, admin), refactor gom về 1 component dùng chung. Props giữ nguyên để khỏi sửa chỗ gọi. Nhớ chạy lại snapshot test.
