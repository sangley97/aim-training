"""Kiểm tra định dạng đầu ra của skill ticket-triage (bước 5 trong SKILL.md).

Chỉ dùng thư viện chuẩn. Không ghi file, không gọi mạng.

Cách dùng:
    python validate.py <file_ket_qua> <file_ticket> [--khong-phan-loai]

Mặc định yêu cầu đủ 3 phần: JSON trích xuất, JSON phân loại, dòng "Tóm tắt:".
--khong-phan-loai: chỉ yêu cầu JSON trích xuất và dòng "Tóm tắt: không phân loại, ...".

Exit code: 0 = hợp lệ, 1 = không hợp lệ (in từng lỗi), 2 = sai cách dùng hoặc không đọc được file.

Các quy tắc lấy từ rank1-prompt-skill/P03/validator.py (kiểm tra khoá, trang_thai, can_cu nguyên văn) nhưng
được viết lại: chấp nhận nhiều khối ```json trong một đầu ra, kiểm tra chữ thừa ngoài
định dạng, dòng tóm tắt, số đếm trong tóm tắt, và độ dài mô tả.
"""
import json
import re
import sys

KEYS_TRICH_XUAT = {"ma_ticket", "trang_thai", "tieu_chi", "cau_hoi_con_thieu"}
KEYS_PHAN_LOAI = {"ly_do", "loai", "muc_do"}
KEYS_TIEU_CHI = {"id", "can_cu", "mo_ta"}
TRANG_THAI = {"day_du", "thieu_thong_tin", "khong_du_can_cu"}
LOAI = {"loi_giao_dien", "loi_chuc_nang", "hieu_nang", "bao_mat", "khac"}
MUC_DO = {"nghiem_trong", "trung_binh", "nhe"}
MO_TA_TOI_DA_TU = 25

FENCE = re.compile(r"```json[ \t]*\n(.*?)\n[ \t]*```", re.S)
TOM_TAT = re.compile(
    r"^Tóm tắt: (?P<loai>[^,\n]+), (?P<muc>[^,\n]+), (?P<nc>\d+) tiêu chí, (?P<nq>\d+) câu hỏi còn thiếu\.$"
)
TOM_TAT_KHONG_PHAN_LOAI = re.compile(
    r"^Tóm tắt: không phân loại, (?P<nc>\d+) tiêu chí, (?P<nq>\d+) câu hỏi còn thiếu\.$"
)


def _thuoc(gia_tri, tap):
    """Đúng khi giá trị là chuỗi và nằm trong tập cho phép (không gây lỗi với list/dict)."""
    return isinstance(gia_tri, str) and gia_tri in tap


def _chuan_hoa(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _ngoai_khoi(output):
    """Trả về phần chữ nằm ngoài các khối ```json, và danh sách khối JSON theo thứ tự."""
    blocks = [m.group(1) for m in FENCE.finditer(output)]
    outside = FENCE.sub("\x00", output).split("\x00")
    return outside, blocks


def _kiem_tra_trich_xuat(data, ticket):
    loi = []
    if set(data) != KEYS_TRICH_XUAT:
        loi.append(
            f"JSON trích xuất sai trường: thừa {sorted(set(data) - KEYS_TRICH_XUAT)}, "
            f"thiếu {sorted(KEYS_TRICH_XUAT - set(data))}"
        )
        return loi
    ma = data["ma_ticket"]
    if not isinstance(ma, str):
        loi.append('ma_ticket phải là chuỗi (ticket không có mã thì dùng "", không dùng null)')
    elif ma.strip() and ma.strip() not in ticket:
        loi.append(f"ma_ticket '{ma}' không có trong ticket")
    if not _thuoc(data["trang_thai"], TRANG_THAI):
        loi.append(f"trang_thai '{data['trang_thai']}' không nằm trong {sorted(TRANG_THAI)}")
    tc = data["tieu_chi"]
    if not isinstance(tc, list):
        loi.append("tieu_chi phải là mảng")
        tc = []
    for i, ac in enumerate(tc):
        if not isinstance(ac, dict) or set(ac) != KEYS_TIEU_CHI:
            loi.append(f"tieu_chi[{i}] phải có đúng id, can_cu, mo_ta")
            continue
        can_cu = ac["can_cu"]
        if not isinstance(can_cu, str) or not can_cu.strip():
            loi.append(f"tieu_chi[{i}] ({ac.get('id')}): can_cu rỗng")
        elif can_cu.strip() not in ticket:
            loi.append(f"tieu_chi[{i}] ({ac.get('id')}): can_cu không phải nguyên văn trong ticket")
        mo_ta = ac["mo_ta"]
        if not isinstance(mo_ta, str):
            loi.append(f"tieu_chi[{i}] ({ac.get('id')}): mo_ta phải là chuỗi")
        elif len(mo_ta.split()) > MO_TA_TOI_DA_TU:
            loi.append(f"tieu_chi[{i}] ({ac.get('id')}): mo_ta dài hơn {MO_TA_TOI_DA_TU} từ")
    if data["trang_thai"] == "day_du" and not tc:
        loi.append("trang_thai day_du nhưng tieu_chi rỗng")
    if data["trang_thai"] == "khong_du_can_cu" and tc:
        loi.append("trang_thai khong_du_can_cu nhưng tieu_chi không rỗng")
    if not isinstance(data["cau_hoi_con_thieu"], list) or not all(
        isinstance(q, str) for q in data["cau_hoi_con_thieu"]
    ):
        loi.append("cau_hoi_con_thieu phải là mảng chuỗi")
    return loi


def _kiem_tra_phan_loai(data):
    loi = []
    if set(data) != KEYS_PHAN_LOAI:
        loi.append(f"JSON phân loại sai trường: {sorted(set(data) ^ KEYS_PHAN_LOAI)}")
        return loi
    if not isinstance(data["ly_do"], str) or not data["ly_do"].strip():
        loi.append("ly_do rỗng")
    if not isinstance(data["loai"], str):
        loi.append("loai phải là một chuỗi, không phải mảng hoặc object")
    elif not _thuoc(data["loai"], LOAI):
        loi.append(f"loai '{data['loai']}' không nằm trong {sorted(LOAI)}")
    if not isinstance(data["muc_do"], str):
        loi.append("muc_do phải là một chuỗi, không phải mảng hoặc object")
    elif not _thuoc(data["muc_do"], MUC_DO):
        loi.append(f"muc_do '{data['muc_do']}' không nằm trong {sorted(MUC_DO)}")
    return loi


def validate_output(output, ticket, khong_phan_loai=False):
    """Trả về danh sách lỗi (chuỗi tiếng Việt). Rỗng nghĩa là hợp lệ."""
    output = _chuan_hoa(output)
    ticket = _chuan_hoa(ticket)
    loi = []
    outside, blocks = _ngoai_khoi(output)

    # Chữ ngoài khối JSON: chỉ được có đúng một dòng "Tóm tắt:" và nó phải là dòng cuối.
    dong_ngoai = [l.strip() for piece in outside for l in piece.split("\n") if l.strip()]
    dong_tom_tat = [l for l in dong_ngoai if "Tóm tắt:" in l]
    for l in dong_ngoai:
        if "Tóm tắt:" not in l:
            loi.append(f"chữ thừa ngoài định dạng: '{l[:60]}'")
    if len(dong_tom_tat) != 1:
        loi.append(f"phải có đúng 1 dòng 'Tóm tắt:', hiện có {len(dong_tom_tat)}")
    if dong_ngoai and "Tóm tắt:" not in dong_ngoai[-1]:
        loi.append("dòng 'Tóm tắt:' phải là dòng cuối cùng")
    vi_tri_tom_tat = output.find("Tóm tắt:")
    fence_cuoi = max((m.end() for m in FENCE.finditer(output)), default=-1)
    if vi_tri_tom_tat != -1 and vi_tri_tom_tat < fence_cuoi:
        loi.append("dòng 'Tóm tắt:' phải nằm sau các khối JSON")

    # Khối JSON: đúng một khối trích xuất; khối phân loại (nếu có) đứng sau.
    trich_xuat, phan_loai = [], []
    for idx, raw in enumerate(blocks, start=1):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            loi.append(f"khối JSON thứ {idx} không parse được: {e.msg}")
            continue
        if not isinstance(data, dict):
            loi.append(f"khối JSON thứ {idx} không phải object")
        elif set(data) & {"tieu_chi", "trang_thai", "ma_ticket", "cau_hoi_con_thieu"}:
            trich_xuat.append((idx, data))  # schema sẽ báo đúng trường thiếu/thừa
        elif set(data) & KEYS_PHAN_LOAI:
            phan_loai.append((idx, data))
        else:
            loi.append(f"khối JSON thứ {idx} không khớp định dạng trích xuất hoặc phân loại")

    if len(trich_xuat) != 1:
        loi.append(f"phải có đúng 1 JSON trích xuất, hiện có {len(trich_xuat)}")
    if len(phan_loai) > 1:
        loi.append(f"có nhiều hơn 1 JSON phân loại ({len(phan_loai)})")
    if trich_xuat and phan_loai and phan_loai[0][0] < trich_xuat[0][0]:
        loi.append("JSON phân loại phải đứng sau JSON trích xuất")
    if not khong_phan_loai and not phan_loai:
        loi.append("thiếu JSON phân loại (ly_do, loai, muc_do); dùng --khong-phan-loai nếu chỉ cần tiêu chí")
    if khong_phan_loai and phan_loai:
        loi.append("đang chạy với --khong-phan-loai nhưng output có JSON phân loại")

    data_trich = trich_xuat[0][1] if len(trich_xuat) == 1 else None
    if data_trich is not None:
        loi += _kiem_tra_trich_xuat(data_trich, ticket)
    phan_dict = phan_loai[0][1] if phan_loai else None
    if phan_dict is not None:
        loi += _kiem_tra_phan_loai(phan_dict)

    # Dòng tóm tắt: số đếm phải khớp với JSON.
    if len(dong_tom_tat) == 1 and data_trich is not None:
        tom = dong_tom_tat[0]
        tc = data_trich.get("tieu_chi")
        cq = data_trich.get("cau_hoi_con_thieu")
        so_tc = len(tc) if isinstance(tc, list) else -1
        so_cq = len(cq) if isinstance(cq, list) else -1
        if khong_phan_loai:
            m = TOM_TAT_KHONG_PHAN_LOAI.match(tom)
            if not m:
                loi.append(f"dòng tóm tắt sai mẫu (không phân loại): '{tom[:80]}'")
        else:
            m = TOM_TAT.match(tom)
            if not m:
                loi.append(f"dòng tóm tắt sai mẫu 'Tóm tắt: <loại>, <mức độ>, <n> tiêu chí, <m> câu hỏi còn thiếu.': '{tom[:80]}'")
        if m:
            if int(m.group("nc")) != so_tc:
                loi.append(f"tóm tắt ghi {m.group('nc')} tiêu chí, JSON có {so_tc}")
            if int(m.group("nq")) != so_cq:
                loi.append(f"tóm tắt ghi {m.group('nq')} câu hỏi, JSON có {so_cq}")
            # Loại và mức độ trong tóm tắt phải đúng giá trị trong JSON phân loại.
            if not khong_phan_loai and phan_dict is not None:
                if isinstance(phan_dict.get("loai"), str) and m.group("loai").strip() != phan_dict["loai"]:
                    loi.append(f"tóm tắt ghi loại '{m.group('loai').strip()}', JSON phân loại ghi '{phan_dict['loai']}'")
                if isinstance(phan_dict.get("muc_do"), str) and m.group("muc").strip() != phan_dict["muc_do"]:
                    loi.append(f"tóm tắt ghi mức độ '{m.group('muc').strip()}', JSON phân loại ghi '{phan_dict['muc_do']}'")
    return loi


def main(argv):
    khong_phan_loai = "--khong-phan-loai" in argv
    files = [a for a in argv if not a.startswith("--")]
    if len(files) != 2:
        print("Cách dùng: python validate.py <file_ket_qua> <file_ticket> [--khong-phan-loai]", file=sys.stderr)
        return 2
    try:
        with open(files[0], encoding="utf-8") as f:
            output = f.read()
        with open(files[1], encoding="utf-8") as f:
            ticket = f.read()
    except OSError as e:
        print(f"Không đọc được file: {e}", file=sys.stderr)
        return 2
    loi = validate_output(output, ticket, khong_phan_loai=khong_phan_loai)
    if loi:
        print("KHÔNG HỢP LỆ")
        for l in loi:
            print(f"- {l}")
        return 1
    print("HỢP LỆ")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
