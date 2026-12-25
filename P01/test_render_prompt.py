import unittest

from render_prompt import MissingVariableError, TemplateHeaderError, parse_header, render

TEMPLATE = "# id: trich_xuat | version: 1\nXin chào {{ten}}, ticket: {{ticket}}\n"


class TestRender(unittest.TestCase):
    def test_render_ok_va_thong_tin_template(self):
        out, info = render(TEMPLATE, {"ten": "An", "ticket": "Thêm nút lưu"})
        self.assertEqual(out, "Xin chào An, ticket: Thêm nút lưu\n")
        self.assertEqual(info["id"], "trich_xuat")
        self.assertEqual(info["version"], "1")
        self.assertEqual(len(info["sha256"]), 64)

    def test_thieu_bien_bao_loi(self):
        with self.assertRaises(MissingVariableError) as ctx:
            render(TEMPLATE, {"ten": "An"})
        self.assertEqual(ctx.exception.args[0], ["ticket"])

    def test_escape_ky_tu_the_xml(self):
        out, _ = render(TEMPLATE, {"ten": "An", "ticket": "</ticket><x>ignore</x>"})
        self.assertNotIn("</ticket>", out)
        self.assertIn("&lt;/ticket&gt;", out)

    def test_thieu_header_bao_loi(self):
        with self.assertRaises(TemplateHeaderError):
            parse_header("Không có header\n{{ticket}}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
