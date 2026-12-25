#!/usr/bin/env python3
"""Render prompt template có biến {{ten_bien}}. Chỉ dùng thư viện chuẩn.

Cách dùng:
    python render_prompt.py <template> <data.json>

Dòng đầu template phải có dạng:
    # id: trich_xuat | version: 1

data.json là object JSON: {"ten_bien": "giá trị", ...}
- Thiếu biến: báo lỗi và thoát mã 2.
- Giá trị biến được escape < > để dữ liệu không đóng/mở thẻ XML của prompt.
- Thông tin id, version, hash SHA-256 của template in ra stderr, prompt đã render in ra stdout.
"""
import hashlib
import json
import re
import sys

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_]\w*)\s*\}\}")
HEADER = re.compile(r"^#\s*id:\s*(\S+?)\s*\|\s*version:\s*(\S+)\s*$")


class MissingVariableError(KeyError):
    """args[0] là danh sách tên biến còn thiếu."""


class TemplateHeaderError(ValueError):
    pass


def parse_header(text):
    lines = text.splitlines()
    first = lines[0] if lines else ""
    m = HEADER.match(first.strip())
    if not m:
        raise TemplateHeaderError("Dòng đầu template phải là '# id: <ten> | version: <so>'")
    parts = text.split("\n", 1)
    body = parts[1].lstrip("\n") if len(parts) > 1 else ""
    return m.group(1), m.group(2), body


def escape(value):
    return str(value).replace("<", "&lt;").replace(">", "&gt;")


def render(text, data):
    template_id, version, body = parse_header(text)
    names = set(PLACEHOLDER.findall(body))
    missing = sorted(n for n in names if n not in data)
    if missing:
        raise MissingVariableError(missing)
    rendered = PLACEHOLDER.sub(lambda m: escape(data[m.group(1)]), body)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return rendered, {"id": template_id, "version": version, "sha256": digest}


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 1
    with open(argv[1], encoding="utf-8") as f:
        text = f.read()
    with open(argv[2], encoding="utf-8") as f:
        data = json.load(f)
    try:
        rendered, info = render(text, data)
    except MissingVariableError as e:
        print("LỖI: thiếu biến: " + ", ".join(e.args[0]), file=sys.stderr)
        return 2
    except TemplateHeaderError as e:
        print("LỖI: " + str(e), file=sys.stderr)
        return 2
    print(f"template={info['id']} version={info['version']} sha256={info['sha256']}", file=sys.stderr)
    sys.stdout.reconfigure(encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
