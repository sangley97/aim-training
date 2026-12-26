"""Validator cho output bước trích xuất. Chỉ dùng thư viện chuẩn."""
import json
import re

KEYS = {"ma_ticket", "trang_thai", "tieu_chi", "cau_hoi_con_thieu"}
STATES = {"day_du", "thieu_thong_tin", "khong_du_can_cu"}
FENCE = re.compile(r"^\s*```(?:json)?\s*\n?(.*?)\n?\s*```\s*$", re.S)


def strip_fence(text):
    """Bỏ khối mã ```json ... ``` bọc ngoài JSON. Không bỏ chữ khác."""
    m = FENCE.match(text)
    return m.group(1) if m else text


def validate_schema(data):
    """Trả về danh sách lỗi; rỗng nghĩa là hợp lệ."""
    errs = []
    if not isinstance(data, dict):
        return ["output không phải object JSON"]
    if set(data) != KEYS:
        errs.append(f"trường không đúng: thừa {sorted(set(data) - KEYS)}, thiếu {sorted(KEYS - set(data))}")
    if data.get("trang_thai") not in STATES:
        errs.append("trang_thai không nằm trong danh sách cho phép")
    tc = data.get("tieu_chi")
    if not isinstance(tc, list):
        errs.append("tieu_chi phải là mảng")
    else:
        for i, ac in enumerate(tc):
            if not isinstance(ac, dict) or set(ac) != {"id", "can_cu", "mo_ta"}:
                errs.append(f"tieu_chi[{i}] phải có đúng id, can_cu, mo_ta")
        if data.get("trang_thai") == "day_du" and len(tc) == 0:
            errs.append("trang_thai day_du nhưng tieu_chi rỗng")
    if not isinstance(data.get("cau_hoi_con_thieu"), list):
        errs.append("cau_hoi_con_thieu phải là mảng")
    return errs


def check_can_cu(data, ticket_text):
    """can_cu phải xuất hiện nguyên văn trong ticket gốc (chống bịa)."""
    errs = []
    for ac in data.get("tieu_chi", []) if isinstance(data, dict) else []:
        if isinstance(ac, dict) and str(ac.get("can_cu", "")).strip() not in ticket_text:
            errs.append(f"{ac.get('id')}: can_cu không có trong ticket gốc")
    return errs


def validate(text, ticket_text):
    try:
        data = json.loads(strip_fence(text))
    except Exception:
        return ["không parse được JSON"]
    return validate_schema(data) + check_can_cu(data, ticket_text)
