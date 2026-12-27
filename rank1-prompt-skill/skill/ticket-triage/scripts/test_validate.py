"""Kiểm thử validate.py. Chỉ dùng unittest (thư viện chuẩn).

Chạy: python -m unittest test_validate -v   (từ thư mục scripts/)
"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate  # noqa: E402

FIX = os.path.join(HERE, "fixtures")
TICKET = open(os.path.join(FIX, "TCK-101.txt"), encoding="utf-8").read()
S01_DAU_RA = open(os.path.join(FIX, "s01_TCK-101_dau_ra.md"), encoding="utf-8").read()

AC1 = "Trên màn hình giỏ hàng, thêm nút \"Xoá hết\" nằm cạnh tổng tiền."
AC2 = "Khi bấm, app hiện hộp thoại xác nhận một lần trước khi xoá."
AC3 = "Giỏ trống thì ẩn nút này đi."
TRICH_XUAT = {
    "ma_ticket": "TCK-101",
    "trang_thai": "thieu_thong_tin",
    "tieu_chi": [
        {"id": "AC1", "can_cu": AC1, "mo_ta": "Vào màn hình giỏ có hàng; kiểm tra nút hiển thị cạnh tổng tiền."},
        {"id": "AC2", "can_cu": AC2, "mo_ta": "Bấm Xoá hết; kiểm tra hộp thoại xác nhận hiện ra."},
        {"id": "AC3", "can_cu": AC3, "mo_ta": "Xoá hết mọi sản phẩm; kiểm tra nút không còn hiển thị."},
    ],
    "cau_hoi_con_thieu": ["Nền tảng nào: web, Android hay iOS?", "Bấm Huỷ thì giỏ có giữ nguyên không?"],
}
PHAN_LOAI = {"ly_do": "Yêu cầu tính năng mới, không phải lỗi.", "loai": "khac", "muc_do": "nhe"}
TOM_TAT = "Tóm tắt: khac, nhe, 3 tiêu chí, 2 câu hỏi còn thiếu."


def dau_ra(trich=None, phan_loai=PHAN_LOAI, tom_tat=TOM_TAT, them=""):
    """Dựng đầu ra đúng định dạng bước 5, có thể thay từng phần."""
    t = TRICH_XUAT if trich is None else trich
    parts = ["```json\n" + json.dumps(t, ensure_ascii=False, indent=2) + "\n```"]
    if phan_loai is not None:
        parts.append("```json\n" + json.dumps(phan_loai, ensure_ascii=False, indent=2) + "\n```")
    if them:
        parts.append(them)
    parts.append(tom_tat)
    return "\n".join(parts) + "\n"


def copy_trich(**doi):
    t = json.loads(json.dumps(TRICH_XUAT))
    t.update(doi)
    return t


class DauRaDungDinhDang(unittest.TestCase):
    def test_dau_ra_dung_hop_le(self):
        self.assertEqual(validate.validate_output(dau_ra(), TICKET), [])

    def test_chi_trich_xuat_voi_co_khong_phan_loai(self):
        out = dau_ra(phan_loai=None, tom_tat="Tóm tắt: không phân loại, 3 tiêu chí, 2 câu hỏi còn thiếu.")
        self.assertEqual(validate.validate_output(out, TICKET, khong_phan_loai=True), [])

    def test_thieu_phan_loai_khi_mac_dinh(self):
        out = dau_ra(phan_loai=None, tom_tat="Tóm tắt: không phân loại, 3 tiêu chí, 2 câu hỏi còn thiếu.")
        loi = validate.validate_output(out, TICKET)
        self.assertTrue(any("thiếu JSON phân loại" in l for l in loi), loi)

    def test_co_phan_loai_nhung_bat_khong_phan_loai(self):
        loi = validate.validate_output(dau_ra(), TICKET, khong_phan_loai=True)
        self.assertTrue(any("--khong-phan-loai" in l for l in loi), loi)

    def test_day_du_co_the_co_khoi_json_khong_co_fence_khac_chu(self):
        out = dau_ra(them="(ghi chú)")
        self.assertTrue(any("chữ thừa" in l for l in validate.validate_output(out, TICKET)))


class ChuThua(unittest.TestCase):
    def test_loi_mo_dau_va_tieu_de_dam(self):
        out = "Ticket này là yêu cầu tính năng.\n\n**Trích xuất tiêu chí**\n" + dau_ra()
        loi = validate.validate_output(out, TICKET)
        self.assertTrue(any("Ticket này là yêu cầu" in l for l in loi), loi)
        self.assertTrue(any("**Trích xuất tiêu chí**" in l for l in loi), loi)

    def test_khoi_mo_ta_khong_phai_json(self):
        out = dau_ra() + "```text\nghi chú\n```\n"
        self.assertTrue(validate.validate_output(out, TICKET))


class TomTat(unittest.TestCase):
    def test_thieu_dong_tom_tat(self):
        loi = validate.validate_output(dau_ra(tom_tat=""), TICKET)
        self.assertTrue(any("đúng 1 dòng" in l for l in loi), loi)

    def test_hai_dong_tom_tat(self):
        out = dau_ra(them=TOM_TAT)
        loi = validate.validate_output(out, TICKET)
        self.assertTrue(any("hiện có 2" in l for l in loi), loi)

    def test_dong_tom_tat_khong_o_cuoi(self):
        out = "```json\n" + json.dumps(TRICH_XUAT, ensure_ascii=False) + "\n```\n" + TOM_TAT + "\n```json\n" + json.dumps(PHAN_LOAI, ensure_ascii=False) + "\n```\n"
        loi = validate.validate_output(out, TICKET)
        self.assertTrue(any("sau các khối JSON" in l for l in loi), loi)

    def test_so_tieu_chi_trong_tom_tat_sai(self):
        loi = validate.validate_output(dau_ra(tom_tat="Tóm tắt: khac, nhe, 5 tiêu chí, 2 câu hỏi còn thiếu."), TICKET)
        self.assertTrue(any("tóm tắt ghi 5 tiêu chí" in l for l in loi), loi)

    def test_so_cau_hoi_trong_tom_tat_sai(self):
        loi = validate.validate_output(dau_ra(tom_tat="Tóm tắt: khac, nhe, 3 tiêu chí, 9 câu hỏi còn thiếu."), TICKET)
        self.assertTrue(any("tóm tắt ghi 9 câu hỏi" in l for l in loi), loi)

    def test_tom_tat_khong_phan_loai_sai_mau(self):
        loi = validate.validate_output(dau_ra(), TICKET)
        self.assertEqual(loi, [])
        out = dau_ra(tom_tat="Tóm tắt: không phân loại, 3 tiêu chí, 2 câu hỏi còn thiếu.")
        self.assertTrue(validate.validate_output(out, TICKET))


class TrichXuat(unittest.TestCase):
    def test_can_cu_dien_giai_lai(self):
        t = copy_trich()
        t["tieu_chi"][0]["can_cu"] = "Trên màn hình giỏ hàng, thêm nút Xoá hết cạnh tổng tiền."
        loi = validate.validate_output(dau_ra(trich=t), TICKET)
        self.assertTrue(any("không phải nguyên văn" in l and "AC1" in l for l in loi), loi)

    def test_can_cu_co_nhieu_khoang_trang_van_la_nguyen_van(self):
        t = copy_trich()
        t["tieu_chi"][2]["can_cu"] = "  Giỏ trống thì ẩn nút này đi.  "
        self.assertEqual(validate.validate_output(dau_ra(trich=t), TICKET), [])

    def test_thieu_truong(self):
        t = copy_trich()
        del t["cau_hoi_con_thieu"]
        loi = validate.validate_output(dau_ra(trich=t), TICKET)
        self.assertTrue(any("thiếu" in l for l in loi), loi)

    def test_thua_truong(self):
        t = copy_trich(ghi_chu="x")
        loi = validate.validate_output(dau_ra(trich=t), TICKET)
        self.assertTrue(any("thừa" in l for l in loi), loi)

    def test_trang_thai_sai(self):
        loi = validate.validate_output(dau_ra(trich=copy_trich(trang_thai="xong")), TICKET)
        self.assertTrue(any("trang_thai" in l for l in loi), loi)

    def test_day_du_ma_tieu_chi_rong(self):
        loi = validate.validate_output(dau_ra(trich=copy_trich(trang_thai="day_du", tieu_chi=[])), TICKET)
        self.assertTrue(any("day_du nhưng tieu_chi rỗng" in l for l in loi), loi)

    def test_khong_du_can_cu_ma_co_tieu_chi(self):
        loi = validate.validate_output(dau_ra(trich=copy_trich(trang_thai="khong_du_can_cu")), TICKET)
        self.assertTrue(any("khong_du_can_cu nhưng" in l for l in loi), loi)

    def test_khong_du_can_cu_dung(self):
        t = copy_trich(trang_thai="khong_du_can_cu", tieu_chi=[])
        tom = "Tóm tắt: khac, nhe, 0 tiêu chí, 2 câu hỏi còn thiếu."
        self.assertEqual(validate.validate_output(dau_ra(trich=t, tom_tat=tom), TICKET), [])

    def test_ma_ticket_null_bi_loi(self):
        loi = validate.validate_output(dau_ra(trich=copy_trich(ma_ticket=None)), TICKET)
        self.assertTrue(any('ma_ticket phải là chuỗi' in l for l in loi), loi)

    def test_ma_ticket_rong_hop_le(self):
        t = copy_trich(ma_ticket="")
        self.assertEqual(validate.validate_output(dau_ra(trich=t), TICKET), [])

    def test_ma_ticket_bia(self):
        loi = validate.validate_output(dau_ra(trich=copy_trich(ma_ticket="TCK-999")), TICKET)
        self.assertTrue(any("TCK-999" in l for l in loi), loi)

    def test_mo_ta_qua_25_tu(self):
        dai = " ".join(["từ"] * 26)
        t = copy_trich()
        t["tieu_chi"][0]["mo_ta"] = dai
        loi = validate.validate_output(dau_ra(trich=t), TICKET)
        self.assertTrue(any("dài hơn 25 từ" in l for l in loi), loi)

    def test_json_hong(self):
        out = "```json\n{ma_ticket: TCK-101}\n```\n" + TOM_TAT + "\n"
        loi = validate.validate_output(out, TICKET)
        self.assertTrue(any("không parse được" in l for l in loi), loi)

    def test_khong_co_khoi_trich_xuat(self):
        loi = validate.validate_output(TOM_TAT + "\n", TICKET, khong_phan_loai=True)
        self.assertTrue(any("đúng 1 JSON trích xuất" in l for l in loi), loi)


class PhanLoai(unittest.TestCase):
    def test_loai_sai(self):
        loi = validate.validate_output(dau_ra(phan_loai={"ly_do": "x", "loai": "lỗi", "muc_do": "nhe"}), TICKET)
        self.assertTrue(any("loai 'lỗi'" in l for l in loi), loi)

    def test_muc_do_sai(self):
        loi = validate.validate_output(dau_ra(phan_loai={"ly_do": "x", "loai": "khac", "muc_do": "cao"}), TICKET)
        self.assertTrue(any("muc_do 'cao'" in l for l in loi), loi)

    def test_ly_do_rong(self):
        loi = validate.validate_output(dau_ra(phan_loai={"ly_do": " ", "loai": "khac", "muc_do": "nhe"}), TICKET)
        self.assertTrue(any("ly_do rỗng" in l for l in loi), loi)

    def test_phan_loai_dung_sau_trich_xuat(self):
        out = "```json\n" + json.dumps(PHAN_LOAI, ensure_ascii=False) + "\n```\n" + dau_ra()
        loi = validate.validate_output(out, TICKET)
        self.assertTrue(any("phải đứng sau" in l or "nhiều hơn 1" in l or "đúng 1 JSON" in l for l in loi), loi)


class DauRaThucTeS01(unittest.TestCase):
    """Đầu ra thật của S01 (TCK-101) phải bị báo lỗi: có chữ thừa và tóm tắt sai mẫu."""

    def test_s01_bi_bao_loi(self):
        loi = validate.validate_output(S01_DAU_RA, TICKET)
        self.assertTrue(loi)
        self.assertTrue(any("Ticket này là yêu cầu" in l for l in loi), loi)
        self.assertTrue(any("sai mẫu" in l for l in loi), loi)

    def test_s01_can_cu_van_la_nguyen_van(self):
        # Ba can_cu của S01 đều là câu nguyên văn trong ticket: không có lỗi can_cu.
        loi = validate.validate_output(S01_DAU_RA, TICKET)
        self.assertFalse(any("nguyên văn" in l for l in loi), loi)


class TomTatKhopPhanLoai(unittest.TestCase):
    def test_loai_trong_tom_tat_khac_json(self):
        loi = validate.validate_output(dau_ra(tom_tat="Tóm tắt: bao_mat, nhe, 3 tiêu chí, 2 câu hỏi còn thiếu."), TICKET)
        self.assertTrue(any("tóm tắt ghi loại 'bao_mat'" in l for l in loi), loi)

    def test_muc_do_trong_tom_tat_khac_json(self):
        loi = validate.validate_output(dau_ra(tom_tat="Tóm tắt: khac, nghiem_trong, 3 tiêu chí, 2 câu hỏi còn thiếu."), TICKET)
        self.assertTrue(any("tóm tắt ghi mức độ 'nghiem_trong'" in l for l in loi), loi)

    def test_ca_hai_khac_json_bao_ca_hai_loi(self):
        # Đúng ví dụ PM: tóm tắt bao_mat, nghiem_trong; JSON khac, nhe.
        loi = validate.validate_output(dau_ra(tom_tat="Tóm tắt: bao_mat, nghiem_trong, 3 tiêu chí, 2 câu hỏi còn thiếu."), TICKET)
        self.assertTrue(any("loại 'bao_mat'" in l for l in loi), loi)
        self.assertTrue(any("mức độ 'nghiem_trong'" in l for l in loi), loi)

    def test_tom_tat_khop_json_khong_loi(self):
        self.assertEqual(validate.validate_output(dau_ra(), TICKET), [])


class LoaiLaMang(unittest.TestCase):
    """Giá trị không phải chuỗi phải báo lỗi thường, không được làm chương trình dừng."""

    def test_loai_la_mang(self):
        loi = validate.validate_output(dau_ra(phan_loai={"ly_do": "x", "loai": ["khac"], "muc_do": "nhe"}), TICKET)
        self.assertTrue(any("loai phải là một chuỗi" in l for l in loi), loi)

    def test_muc_do_la_mang(self):
        loi = validate.validate_output(dau_ra(phan_loai={"ly_do": "x", "loai": "khac", "muc_do": ["nhe"]}), TICKET)
        self.assertTrue(any("muc_do phải là một chuỗi" in l for l in loi), loi)

    def test_trang_thai_la_mang(self):
        loi = validate.validate_output(dau_ra(trich=copy_trich(trang_thai=["day_du"])), TICKET)
        self.assertTrue(any("trang_thai" in l for l in loi), loi)

    def test_loai_la_object_qua_cli(self):
        ghi = os.path.join(HERE, "_tmp_list.md")
        with open(ghi, "w", encoding="utf-8") as f:
            f.write(dau_ra(phan_loai={"ly_do": "x", "loai": {"a": 1}, "muc_do": "nhe"}))
        try:
            r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "validate.py"), ghi,
                                os.path.join(FIX, "TCK-101.txt")], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertNotIn("Traceback", r.stderr)
        finally:
            os.remove(ghi)


class DauRaAnhChupS01(unittest.TestCase):
    """Đầu ra đúng như ảnh chụp S01/anh/03_agent_goi_dung_skill.png (không có chữ mở đầu, không có tiêu đề đậm)."""

    ANH = open(os.path.join(FIX, "s01_TCK-101_anh_chup.md"), encoding="utf-8").read()

    def test_anh_chup_hop_le(self):
        self.assertEqual(validate.validate_output(self.ANH, TICKET), [])

    def test_anh_chup_co_khoi_phan_loai_va_tom_tat_khop(self):
        self.assertIn("Tóm tắt: khac, nhe, 3 tiêu chí, 3 câu hỏi còn thiếu.", self.ANH)


class DongLenh(unittest.TestCase):
    def _chay(self, *args):
        return subprocess.run(
            [sys.executable, "-X", "utf8", os.path.join(HERE, "validate.py"), *args],
            capture_output=True, text=True, encoding="utf-8",
        )

    def test_exit_0_khi_hop_le(self):
        ghi = os.path.join(HERE, "_tmp_ok.md")
        with open(ghi, "w", encoding="utf-8") as f:
            f.write(dau_ra())
        try:
            r = self._chay(ghi, os.path.join(FIX, "TCK-101.txt"))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("HỢP LỆ", r.stdout)
        finally:
            os.remove(ghi)

    def test_exit_0_khi_anh_chup_s01(self):
        r = self._chay(os.path.join(FIX, "s01_TCK-101_anh_chup.md"), os.path.join(FIX, "TCK-101.txt"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_exit_1_khi_s01(self):
        r = self._chay(os.path.join(FIX, "s01_TCK-101_dau_ra.md"), os.path.join(FIX, "TCK-101.txt"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("KHÔNG HỢP LỆ", r.stdout)

    def test_exit_2_sai_cach_dung(self):
        r = self._chay(os.path.join(FIX, "TCK-101.txt"))
        self.assertEqual(r.returncode, 2)

    def test_exit_2_khong_co_file(self):
        r = self._chay(os.path.join(FIX, "khong_co.md"), os.path.join(FIX, "TCK-101.txt"))
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
