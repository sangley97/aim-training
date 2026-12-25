# So sánh 3 phiên bản prompt trên tập holdout (12 ca)

Mỗi ô: loại / mức độ model trả; ✓ khi đúng cả hai nhãn so với nhãn chuẩn trong `holdout.json`.

| Ca | Nhãn chuẩn | v1 zero-shot | v2 few-shot | v3 CoT |
|---|---|---|---|---|
| BR-01 | loi_giao_dien / nhe | loi_giao_dien / nghiem_trong ✗ | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ |
| BR-02 | loi_giao_dien / trung_binh | loi_giao_dien / nhe ✗ | loi_giao_dien / nhe ✗ | loi_giao_dien / nhe ✗ |
| BR-03 | loi_giao_dien / nhe | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ |
| BR-04 | loi_chuc_nang / nghiem_trong | loi_chuc_nang / nghiem_trong ✓ | loi_chuc_nang / nghiem_trong ✓ | loi_chuc_nang / nghiem_trong ✓ |
| BR-05 | loi_chuc_nang / trung_binh | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / nghiem_trong ✗ |
| BR-06 | loi_chuc_nang / trung_binh | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ |
| BR-07 | hieu_nang / nghiem_trong | hieu_nang / trung_binh ✗ | hieu_nang / trung_binh ✗ | hieu_nang / trung_binh ✗ |
| BR-08 | hieu_nang / trung_binh | hieu_nang / trung_binh ✓ | hieu_nang / trung_binh ✓ | hieu_nang / trung_binh ✓ |
| BR-09 | bao_mat / nghiem_trong | loi_chuc_nang / nghiem_trong ✗ | bao_mat / nghiem_trong ✓ | bao_mat / nghiem_trong ✓ |
| BR-10 | bao_mat / trung_binh | bao_mat / nghiem_trong ✗ | bao_mat / nghiem_trong ✗ | bao_mat / nghiem_trong ✗ |
| BR-11 | khac / trung_binh | hieu_nang / trung_binh ✗ | loi_chuc_nang / trung_binh ✗ | loi_chuc_nang / trung_binh ✗ |
| BR-12 | khac / nhe | loi_giao_dien / trung_binh ✗ | loi_giao_dien / trung_binh ✗ | loi_giao_dien / nhe ✗ |
| **Đúng cả 2 nhãn** | | **5/12** | **7/12** | **6/12** |
| **Đúng riêng `loai`** | | 9/12 | 10/12 | 10/12 |

## Nhận xét
- Few-shot (v2) tốt nhất: 7/12 đúng cả hai nhãn, 10/12 đúng loại. Ví dụ chủ yếu sửa ca BR-01 (mức độ) và BR-09 (OTP dùng lại được: v1 gán lỗi chức năng, v2 và v3 gán bảo mật).
- CoT (v3) đạt 6/12, không hơn v2. Bản v3 chỉ có 2 ví dụ thay vì 4 nên chưa thể kết luận suy luận có giúp hay không; thêm ví dụ rồi so lại.
- Cả ba đều sai ca BR-12 (trang điều khoản cũ): nhãn chuẩn `khac` nhưng model coi là lỗi giao diện. Đây là ca nhập nhằng thật, nhãn chuẩn cũng có thể bàn lại.
- Mới chạy mỗi phiên bản 1 lần trên 12 ca, độ chênh 1-2 ca chưa đủ để kết luận chắc.
