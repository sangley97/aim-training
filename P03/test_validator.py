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


if __name__ == "__main__":
    unittest.main(verbosity=2)
