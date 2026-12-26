Ticket này là yêu cầu tính năng, không phải bug. Kết quả triage:

**Trích xuất tiêu chí** (`prompt_trich_xuat_v2`)

```json
{
  "ma_ticket": "TCK-101",
  "trang_thai": "thieu_thong_tin",
  "tieu_chi": [
    {
      "id": "AC1",
      "can_cu": "Trên màn hình giỏ hàng, thêm nút \"Xoá hết\" nằm cạnh tổng tiền.",
      "mo_ta": "Vào màn hình giỏ có hàng; kiểm tra nút \"Xoá hết\" hiển thị cạnh tổng tiền."
    },
    {
      "id": "AC2",
      "can_cu": "Khi bấm, app hiện hộp thoại xác nhận một lần trước khi xoá.",
      "mo_ta": "Bấm \"Xoá hết\"; kiểm tra hộp thoại xác nhận hiện ra và giỏ chưa bị xoá trước khi xác nhận."
    },
    {
      "id": "AC3",
      "can_cu": "Giỏ trống thì ẩn nút này đi.",
      "mo_ta": "Xoá hết mọi sản phẩm trong giỏ (hoặc giỏ mới trống); kiểm tra nút \"Xoá hết\" không còn hiển thị."
    }
  ],
  "cau_hoi_con_thieu": [
    "Bấm \"Huỷ\" trong hộp thoại xác nhận thì giỏ hàng có giữ nguyên không?",
    "Nền tảng nào: web, Android, iOS hay cả ba?",
    "\"Xác nhận một lần\" nghĩa là chỉ một bước xác nhận, hay hộp thoại không được hiện lại sau khi đã xác nhận?",
    "Nội dung và nhãn nút của hộp thoại xác nhận là gì?",
    "Khi giỏ đang trống và người dùng thêm sản phẩm mới, nút \"Xoá hết\" có hiện lại không?"
  ]
}
```

**Phân loại** (`prompt_phan_loai_v2`)

```json
{
  "ly_do": "Đây là yêu cầu tính năng mới, không phải lỗi. Không có chức năng nào đang chạy sai, nên mức độ nghiêm trọng không áp dụng; chọn nhe chỉ để đủ định dạng.",
  "loai": "khac",
  "muc_do": "nhe"
}
```

**Tóm tắt:** yêu cầu tính năng (khac), mức độ không áp dụng (ghi nhe), 3 tiêu chí, 5 câu hỏi còn thiếu. Cần làm rõ đặc biệt là hành vi khi bấm Huỷ và nền tảng áp dụng trước khi test.