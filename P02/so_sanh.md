# So sánh 3 phiên bản prompt trên tập holdout (12 ca)

Mỗi ô: loại / mức độ model trả; ✓ khi đúng cả hai nhãn so với nhãn chuẩn trong `holdout.json`.

| Ca | Nhãn chuẩn | v1 zero-shot | v2 few-shot | v3 CoT |
|---|---|---|---|---|
| BR-01 | loi_giao_dien / nhe | loi_giao_dien / nghiem_trong ✗ | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ |
| BR-02 | loi_giao_dien / trung_binh | loi_giao_dien / nhe ✗ | loi_giao_dien / nhe ✗ | loi_giao_dien / nhe ✗ |
| BR-03 | loi_giao_dien / nhe | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ |
| BR-04 | loi_chuc_nang / nghiem_trong | loi_chuc_nang / nghiem_trong ✓ | loi_chuc_nang / nghiem_trong ✓ | loi_chuc_nang / nghiem_trong ✓ |
| BR-05 | loi_chuc_nang / trung_binh | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ |
| BR-06 | loi_chuc_nang / trung_binh | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ |
| BR-07 | hieu_nang / nghiem_trong | hieu_nang / trung_binh ✗ | hieu_nang / trung_binh ✗ | hieu_nang / trung_binh ✗ |
| BR-08 | hieu_nang / trung_binh | hieu_nang / trung_binh ✓ | hieu_nang / trung_binh ✓ | hieu_nang / trung_binh ✓ |
| BR-09 | bao_mat / nghiem_trong | loi_chuc_nang / nghiem_trong ✗ | bao_mat / nghiem_trong ✓ | bao_mat / nghiem_trong ✓ |
| BR-10 | bao_mat / trung_binh | bao_mat / nghiem_trong ✗ | bao_mat / nghiem_trong ✗ | bao_mat / nghiem_trong ✗ |
| BR-11 | khac / trung_binh | hieu_nang / trung_binh ✗ | loi_chuc_nang / trung_binh ✗ | loi_chuc_nang / trung_binh ✗ |
| BR-12 | khac / nhe | loi_giao_dien / trung_binh ✗ | loi_giao_dien / trung_binh ✗ | loi_giao_dien / nhe ✗ |
| **Đúng cả 2 nhãn** | | **5/12** | **7/12** | **7/12** |
| **Đúng riêng `loai`** | | 9/12 | 10/12 | 10/12 |

Ghi chú: v1 và v2 giữ kết quả chạy trước đó (không chạy lại). v3 đã chạy lại một lần trên 12 ca với đúng 4 ví dụ như v2 cộng đoạn `<suy_luan>`; bản v3 cũ chỉ có 2 ví dụ, được 6/12 (lưu tạm ngoài repo).

## Nhận xét
- Few-shot (v2) đạt 7/12 đúng cả hai nhãn, 10/12 đúng loại. Ví dụ sửa được BR-01 (mức độ: v1 gán nghiêm trọng, v2 và v3 gán nhẹ) và BR-09 (OTP dùng lại: v1 gán lỗi chức năng, v2 và v3 gán bảo mật).
- CoT (v3, 4 ví dụ + suy luận) đạt 7/12, bằng v2. Giữa v2 và v3 chỉ khác ở BR-12 (v2 gán lỗi giao diện trung bình, v3 gán lỗi giao diện nhẹ; cả hai đều sai loại). Bản v3 cũ với 2 ví dụ đạt 6/12, nhưng lần đó cả ví dụ và suy luận đều khác, nên chưa tách được tác dụng của riêng CoT.
- Cả ba phiên bản đều sai BR-02, BR-07, BR-10, BR-11, BR-12 (ít nhất ở một nhãn). BR-07 (tải 12 giây, nhãn chuẩn nghiêm trọng) model đánh giá thấp hơn nhãn chuẩn; BR-10 (thẻ thanh toán bị ghi vào nhật ký, nhãn chuẩn trung bình) model đánh giá cao hơn. BR-11 và BR-12 là ca nhập nhằng về loại; nhãn chuẩn có thể cần bàn lại.
- Mỗi phiên bản mới chạy 1 lần trên 12 ca; chênh 1 ca chưa đủ để kết luận chắc chắn.
