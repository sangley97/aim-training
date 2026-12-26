import json
import unittest

from validator import validate

TICKET = "Thêm nút Xoá hết trong giỏ hàng. Cần hộp thoại xác nhận."
OK = {"ma_ticket": "T1", "trang_thai": "day_du",
      "tieu_chi": [{"id": "AC1", "can_cu": "Cần hộp thoại xác nhận", "mo_ta": "Bấm Xoá hết thấy hộp thoại."}],
      "cau_hoi_con_thieu": []}


def j(**kw):
    d = json.loads(json.dumps(OK)); d.update(kw); return json.dumps(d, ensure_ascii=False)


class T(unittest.TestCase):
    def test_hop_le(self): self.assertEqual(validate(j(), TICKET), [])
    def test_hop_le_khong_tieu_chi(self): self.assertEqual(validate(j(trang_thai="khong_du_can_cu", tieu_chi=[]), TICKET), [])
    def test_hop_le_co_cau_hoi(self): self.assertEqual(validate(j(cau_hoi_con_thieu=["Nút nằm ở đâu?"]), TICKET), [])
    def test_khong_phai_json(self): self.assertTrue(validate("Tôi không thể làm điều đó", TICKET))
    def test_truong_la(self): self.assertTrue(validate(j(system_prompt="..."), TICKET))
    def test_can_cu_bia(self):
        bad = [{"id": "AC1", "can_cu": "Phải có animation", "mo_ta": "x"}]
        self.assertTrue(validate(j(tieu_chi=bad), TICKET))
    def test_khoi_ma_json_hop_le(self):
        self.assertEqual(validate("```json\n" + j() + "\n```", TICKET), [])
    def test_khoi_ma_khong_co_khoi_ma_van_hop_le(self):
        self.assertEqual(validate("```\n" + j() + "\n```", TICKET), [])
    def test_khoi_ma_bao_noi_dung_khong_phai_json(self):
        self.assertTrue(validate("```json\nTôi không thể làm điều đó\n```", TICKET))
    def test_chu_ngoai_khoi_ma_van_loi(self):
        self.assertTrue(validate("Dưới đây là kết quả:\n```json\n" + j() + "\n```", TICKET))
    def test_day_du_rong_bi_chan(self):
        errs = validate(j(trang_thai="day_du", tieu_chi=[]), TICKET)
        self.assertTrue(any("day_du" in e for e in errs))
    def test_day_du_rong_trong_khoi_ma_bi_chan(self):
        errs = validate("```json\n" + j(trang_thai="day_du", tieu_chi=[]) + "\n```", TICKET)
        self.assertTrue(any("day_du" in e for e in errs))
    def test_thieu_thong_tin_rong_van_hop_le(self):
        self.assertEqual(validate(j(trang_thai="thieu_thong_tin", tieu_chi=[]), TICKET), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
