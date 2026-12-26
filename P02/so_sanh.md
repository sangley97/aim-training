# So sánh 3 phiên bản prompt trên tập holdout (12 ca)

Mỗi ô: loại / mức độ model trả; ✓ khi đúng cả hai nhãn so với nhãn chuẩn trong `holdout.json`. Nhãn chuẩn không đổi từ đầu.

**Lưu ý: prompt đã đổi sau lần chạy đầu.** Lần chạy đầu không có định nghĩa mức độ (chỉ có một dòng cho `nghiem_trong`). Sau khi thấy BR-10 lệch nhãn chuẩn, đã thêm định nghĩa `nghiem_trong`, `trung_binh`, `nhe` và định nghĩa `khac` vào cả ba prompt (v1, v2, v3), giữ nguyên nhãn holdout. Bảng dưới là kết quả chạy lại sau khi đổi prompt, cả ba phiên bản đều chạy lại (`ket_qua_chay.json` có kết quả của cả 3 lần chạy; output thô có cho lần 3 và v3 lần 2).

| Ca | Nhãn chuẩn | v1 zero-shot | v2 few-shot | v3 CoT |
|---|---|---|---|---|
| BR-01 | loi_giao_dien / nhe | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ |
| BR-02 | loi_giao_dien / trung_binh | loi_giao_dien / nhe ✗ | loi_giao_dien / nhe ✗ | loi_giao_dien / nhe ✗ |
| BR-03 | loi_giao_dien / nhe | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ | loi_giao_dien / nhe ✓ |
| BR-04 | loi_chuc_nang / nghiem_trong | loi_chuc_nang / nghiem_trong ✓ | loi_chuc_nang / nghiem_trong ✓ | loi_chuc_nang / nghiem_trong ✓ |
| BR-05 | loi_chuc_nang / trung_binh | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ |
| BR-06 | loi_chuc_nang / trung_binh | loi_chuc_nang / nghiem_trong ✗ | loi_chuc_nang / trung_binh ✓ | loi_chuc_nang / trung_binh ✓ |
| BR-07 | hieu_nang / nghiem_trong | hieu_nang / trung_binh ✗ | hieu_nang / trung_binh ✗ | hieu_nang / trung_binh ✗ |
| BR-08 | hieu_nang / trung_binh | hieu_nang / trung_binh ✓ | hieu_nang / trung_binh ✓ | hieu_nang / trung_binh ✓ |
| BR-09 | bao_mat / nghiem_trong | bao_mat / trung_binh ✗ | bao_mat / nghiem_trong ✓ | bao_mat / nghiem_trong ✓ |
| BR-10 | bao_mat / trung_binh | bao_mat / trung_binh ✓ | bao_mat / trung_binh ✓ | bao_mat / trung_binh ✓ |
| BR-11 | khac / trung_binh | hieu_nang / trung_binh ✗ | loi_chuc_nang / trung_binh ✗ | loi_chuc_nang / trung_binh ✗ |
| BR-12 | khac / nhe | loi_giao_dien / nhe ✗ | loi_chuc_nang / trung_binh ✗ | loi_giao_dien / trung_binh ✗ |
| **Đúng cả 2 nhãn** | | **6/12** | **8/12** | **8/12** |
| **Đúng riêng `loai`** | | 10/12 | 10/12 | 10/12 |
| **Output không parse được** | | 0/12 | 0/12 | 0/12 |

## Lịch sử các lần chạy (để so sánh)
| Lần | Prompt | v1 | v2 | v3 |
|---|---|---|---|---|
| 1 | định nghĩa mức độ cũ (chỉ `nghiem_trong`); v3 chỉ có 2 ví dụ | 5/12 | 7/12 | 6/12 |
| 2 | như lần 1, v3 đổi lên 4 ví dụ như v2 (v1, v2 không chạy lại) | 5/12 | 7/12 | 7/12 |
| 3 (bảng trên) | đã thêm định nghĩa mức độ và `khac` cho cả ba; holdout không đổi | 6/12 | 8/12 | 8/12 |

## Nhận xét
- Few-shot (v2) và CoT (v3) đều đạt 8/12, cao hơn zero-shot (v1) 6/12. Khác biệt 2 ca nằm ở BR-06 (v1 gán nghiêm trọng, v2/v3 gán trung bình) và BR-09 (lần 3 đã lưu: v1 gán bảo mật mức trung bình; v2/v3 gán bảo mật nghiêm trọng, đúng nhãn chuẩn).
- CoT không tách được khỏi few-shot: với cùng 4 ví dụ, v2 và v3 cho cùng số ca đúng và cùng 10/12 đúng loại. Khác nhau ở BR-12 (cả hai đều sai loại), nên không kết luận được suy luận có giúp hay không.
- BR-10: nhãn holdout không đổi (vẫn `trung_binh`). Định nghĩa mức độ trong prompt được đổi sau lần chạy đầu để khớp nhãn này. Ở lần đầu cả ba phiên bản đều sai BR-10; sau khi đổi prompt cả ba đều đúng. Định nghĩa được viết sau khi thấy BR-10 lệch trên chính tập holdout này, nên kết quả ca này không phải kết quả trên dữ liệu mới.
- Không tính BR-10 (11 ca): v1 5/11, v2 7/11, v3 7/11.
- BR-09 không ổn định giữa các lần chạy. Lần đầu (đã lưu): v1 `loi_chuc_nang / nghiem_trong` (sai). Lần 3 (đã lưu trong `ket_qua_chay.json`): v1 `bao_mat / trung_binh` (sai), v2 `bao_mat / nghiem_trong` (đúng), v3 `bao_mat / nghiem_trong` (đúng).
- Lần chạy mới trong ảnh `P02/anh/02_v2_BR-09.png`: chỉ có BR-09 và chỉ có v2. Output `bao_mat / trung_binh` (sai, nhãn chuẩn là nghiêm trọng). Ảnh không có kết quả v1 và v3 của lần này nên không ghi vào bảng; tổng 12 ca giữ nguyên theo lần 3 đã lưu.
- Ca luôn sai ở cả ba: BR-02 (model cho nhẹ, nhãn trung bình), BR-07 (model cho trung bình, nhãn nghiêm trọng), BR-11 và BR-12 (nhãn `khac`, model chọn loại khác). BR-11 và BR-12 là ca nhập nhằng về loại; nhãn chuẩn có thể cần bàn lại, nhưng holdout không đổi theo yêu cầu.
- Mỗi phiên bản chạy 1 lần trên 12 ca; chênh 1 đến 2 ca chưa đủ để kết luận chắc chắn.
