"""Thế giới Tu Tiên: 10 Nguyên Tố, 6 Tư Chất, 30 Cảnh Giới, Tông Môn, Bí Cảnh, Vạn Bảo Các."""

import random

# ==============================================================================
# 1. 10 NGUYÊN TỐ (Ngũ Hành phổ biến -> Biến dị hiếm -> Vô nghìn năm có một)
# ==============================================================================
ELEMENTS_INFO = {
    "Kim": {"group": "ngu_hanh", "label": "Kim", "color": "#f5d76e", "desc": "Sắc bén cương mãnh, chuyên về công kích."},
    "Mộc": {"group": "ngu_hanh", "label": "Mộc", "color": "#51cf66", "desc": "Sinh cơ dồi dào, hồi phục mạnh mẽ."},
    "Thủy": {"group": "ngu_hanh", "label": "Thủy", "color": "#4dabf7", "desc": "Nhu hòa linh hoạt, công thủ toàn diện."},
    "Hỏa": {"group": "ngu_hanh", "label": "Hỏa", "color": "#ff6b6b", "desc": "Bùng nổ cuồng bạo, sát thương cực cao."},
    "Thổ": {"group": "ngu_hanh", "label": "Thổ", "color": "#d9a066", "desc": "Hậu trọng vững chắc, phòng thủ kiên cố."},
    "Phong": {"group": "hiem", "label": "Phong", "color": "#63e6be", "desc": "Nguyên tố hiếm — Tốc độ phiêu dật, linh khí lưu chuyển nhanh."},
    "Lôi": {"group": "hiem", "label": "Lôi", "color": "#b197fc", "desc": "Nguyên tố hiếm — Thiên lôi bá đạo, khắc chế ma đạo & thiên kiếp."},
    "Quang": {"group": "hiem", "label": "Quang", "color": "#fff3bf", "desc": "Nguyên tố hiếm — Thánh quang chiếu rọi, tâm cảnh kiên định."},
    "Ám": {"group": "hiem", "label": "Ám", "color": "#9775fa", "desc": "Nguyên tố hiếm — U ám huyền bí, thôn phệ linh khí cực mạnh."},
    "Vô": {"group": "vo", "label": "Vô", "color": "#f783ac", "desc": "Nghìn năm có một — Vô Cực Hỗn Độn, dung nạp vạn đạo!"},
}

NGU_HANH_ELEMENTS = ["Kim", "Mộc", "Thủy", "Hỏa", "Thổ"]
RARE_ELEMENTS = ["Phong", "Lôi", "Quang", "Ám"]

# ==============================================================================
# 2. 6 BẬC TƯ CHẤT (Tiên > Thiên > Cực > Thượng > Trung > Hạ)
# ==============================================================================
APTITUDE_ORDER = ["ha", "trung", "thuong", "cuc", "thien", "tien"]

APTITUDES = {
    "ha": {
        "code": "ha",
        "name": "Hạ",
        "title": "Hạ Phẩm Tư Chất",
        "rank": 0,
        "speed_bonus": 100,
        "color": "#94a3b8",
        "desc": "4-5 nguyên tố Ngũ Hành tạp tạp, tu luyện chậm nhưng kiên trì vẫn có thể nghịch thiên.",
    },
    "trung": {
        "code": "trung",
        "name": "Trung",
        "title": "Trung Phẩm Tư Chất",
        "rank": 1,
        "speed_bonus": 125,
        "color": "#60a5fa",
        "desc": "3 nguyên tố Ngũ Hành hoặc 4 nguyên tố kèm nguyên tố hiếm.",
    },
    "thuong": {
        "code": "thuong",
        "name": "Thượng",
        "title": "Thượng Phẩm Tư Chất",
        "rank": 2,
        "speed_bonus": 155,
        "color": "#38d9a9",
        "desc": "Song Linh Căn Ngũ Hành hoặc Tam Linh Căn kèm nguyên tố hiếm. Đủ sức chạm Cực Cảnh Luyện Thể Tầng 10!",
    },
    "cuc": {
        "code": "cuc",
        "name": "Cực",
        "title": "Cực Phẩm Tư Chất",
        "rank": 3,
        "speed_bonus": 195,
        "color": "#c084fc",
        "desc": "Đơn nguyên tố Ngũ Hành hoặc Song nguyên tố có biến dị hiếm. Đủ sức đột phá Trúc Cơ / Kim Đan Tầng 10!",
    },
    "thien": {
        "code": "thien",
        "name": "Thiên",
        "title": "Thiên Phẩm Tư Chất",
        "rank": 4,
        "speed_bonus": 250,
        "color": "#f59e0b",
        "desc": "Đơn nguyên tố hiếm (Phong/Lôi/Quang/Ám) hoặc Song nguyên tố hiếm. Đủ sức chạm Trúc Cơ / Kim Đan Tầng 11!",
    },
    "tien": {
        "code": "tien",
        "name": "Tiên",
        "title": "Tiên Phẩm Tư Chất",
        "rank": 5,
        "speed_bonus": 360,
        "color": "#f472b6",
        "desc": "Tư chất nghịch thiên (Vô nguyên tố nghìn năm có một hoặc Đơn nguyên tố hiếm cực tinh thuần). Đủ sức đạt Trúc Cơ & Kim Đan Tầng 12!",
    },
}


def roll_aptitude_and_elements() -> dict:
    """Quay ngẫu nhiên Nguyên Tố & Tư Chất theo cơ duyên (tất cả tùy duyên)."""
    # 1/1000 cơ duyên: Nguyên tố Vô — nghìn năm có một!
    if random.randint(1, 1000) == 1:
        apt = APTITUDES["tien"]
        return {
            "aptitude_code": "tien",
            "aptitude_name": apt["title"],
            "elements": ["Vô"],
            "elements_str": "Vô",
            "linh_can": "Tiên Phẩm — Vô Nguyên Tố (Nghìn Năm Có Một)",
            "linh_can_bonus": 500,
        }

    # Quay số lượng nguyên tố (1..5): ít nguyên tố càng tinh thuần và hiếm hơn
    count = random.choices([1, 2, 3, 4, 5], weights=[11, 22, 28, 23, 16], k=1)[0]

    # Chọn các nguyên tố cụ thể: Ngũ Hành phổ biến, Phong/Lôi/Quang/Ám hiếm hơn
    pool_elements = NGU_HANH_ELEMENTS + RARE_ELEMENTS
    pool_weights = [18, 18, 18, 18, 18, 4, 3.5, 2.5, 2.5]

    chosen: list[str] = []
    avail_e = pool_elements[:]
    avail_w = pool_weights[:]
    for _ in range(count):
        pick = random.choices(avail_e, weights=avail_w, k=1)[0]
        idx = avail_e.index(pick)
        chosen.append(pick)
        avail_e.pop(idx)
        avail_w.pop(idx)

    rare_count = sum(1 for e in chosen if e in RARE_ELEMENTS)

    # Phân định 6 bậc Tư Chất dựa theo SỐ LƯỢNG nguyên tố và NGUYÊN TỐ ĐÓ LÀ GÌ
    if count == 1:
        if rare_count == 1:
            # Đơn nguyên tố hiếm: có 25% cơ duyên cực tinh thuần đạt Tiên Phẩm, 75% đạt Thiên Phẩm
            apt_code = "tien" if random.random() < 0.25 else "thien"
        else:
            # Đơn nguyên tố Ngũ Hành: 35% Thiên Phẩm, 65% Cực Phẩm
            apt_code = "thien" if random.random() < 0.35 else "cuc"
    elif count == 2:
        if rare_count == 2:
            apt_code = "thien"
        elif rare_count == 1:
            apt_code = "cuc"
        else:
            apt_code = "thuong"
    elif count == 3:
        apt_code = "thuong" if rare_count >= 1 else "trung"
    elif count == 4:
        apt_code = "trung" if rare_count >= 1 else "ha"
    else:
        apt_code = "ha"

    apt = APTITUDES[apt_code]
    # Thêm chút gia trì nếu có nguyên tố hiếm
    bonus = apt["speed_bonus"] + rare_count * 15
    elem_text = " · ".join(chosen)
    root_type_label = {1: "Đơn", 2: "Song", 3: "Tam", 4: "Tứ", 5: "Ngũ"}[count]

    return {
        "aptitude_code": apt_code,
        "aptitude_name": apt["title"],
        "elements": chosen,
        "elements_str": ",".join(chosen),
        "linh_can": f"{apt['title']} — {root_type_label} Linh Căn ({elem_text})",
        "linh_can_bonus": bonus,
    }


# ==============================================================================
# 3. 30 CẤP CẢNH GIỚI TU TIÊN
# ==============================================================================
STANDARD_STAGES = ["Sơ Kỳ", "Trung Kỳ", "Thượng Kỳ", "Viên Mãn"]

REALM_DEFINITIONS = [
    # Cấp 1: Luyện Thể (10 tầng, tầng 10 là Cực Cảnh cho tư chất tốt từ Thượng trở lên)
    {"level": 1, "name": "Luyện Thể", "seal": "體", "mode": "luyen_the", "min_break_stage": 9, "max_stage": 10},
    # Cấp 2: Trúc Cơ (12 tầng: 1-9 thường, 10 Cực, 11 Thiên, 12 Tiên)
    {"level": 2, "name": "Trúc Cơ", "seal": "築", "mode": "truc_co", "min_break_stage": 9, "max_stage": 12},
    # Cấp 3: Kim Đan (12 tầng: phụ thuộc cả Tư Chất lẫn tầng Trúc Cơ đã đạt!)
    {"level": 3, "name": "Kim Đan", "seal": "丹", "mode": "kim_dan", "min_break_stage": 9, "max_stage": 12},
    # Cấp 4 -> 30: mỗi cấp 4 giai đoạn (Sơ Kỳ, Trung Kỳ, Thượng Kỳ, Viên Mãn)
    {"level": 4, "name": "Nguyên Anh", "seal": "嬰", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 5, "name": "Hóa Thần", "seal": "神", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 6, "name": "Luyện Hư", "seal": "虛", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 7, "name": "Hợp Thể", "seal": "合", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 8, "name": "Đại Thừa", "seal": "乘", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 9, "name": "Độ Kiếp", "seal": "劫", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 10, "name": "Tán Tiên", "seal": "散", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 11, "name": "Địa Tiên", "seal": "地", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 12, "name": "Thiên Tiên", "seal": "天", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 13, "name": "Chân Tiên", "seal": "真", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 14, "name": "Huyền Tiên", "seal": "玄", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 15, "name": "Kim Tiên", "seal": "金", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 16, "name": "Thái Ất Kim Tiên", "seal": "乙", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 17, "name": "Đại La Kim Tiên", "seal": "羅", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 18, "name": "Tiên Vương", "seal": "王", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 19, "name": "Tiên Tôn", "seal": "尊", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 20, "name": "Tiên Đế", "seal": "帝", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 21, "name": "Chuẩn Thánh", "seal": "準", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 22, "name": "Thánh Nhân", "seal": "聖", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 23, "name": "Thánh Vương", "seal": "皇", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 24, "name": "Đại Thánh", "seal": "大", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 25, "name": "Thần Quân", "seal": "君", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 26, "name": "Thần Vương", "seal": "神", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 27, "name": "Thần Đế", "seal": "穹", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 28, "name": "Hỗn Nguyên Đại Đế", "seal": "元", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 29, "name": "Hồng Mông Chí Tôn", "seal": "鴻", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
    {"level": 30, "name": "Đạo Tổ", "seal": "道", "mode": "standard", "min_break_stage": 4, "max_stage": 4},
]

# Sinh bảng thông số cân bằng cho toàn bộ 30 cấp
REALMS: list[dict] = []
for idx, r in enumerate(REALM_DEFINITIONS):
    scale = int(1.62 ** idx * 100)
    REALMS.append(
        {
            **r,
            "index": idx,
            "base_tu_vi": max(100, scale),
            "hp_gain": max(25, int(30 * (1.42 ** idx))),
            "atk_gain": max(5, int(6 * (1.42 ** idx))),
            "def_gain": max(3, int(3 * (1.42 ** idx))),
            "breakthrough_rate": max(25, 94 - idx * 2),
        }
    )


def get_allowed_max_stage(realm_index: int, aptitude_code: str, truc_co_peak: int = 0) -> int:
    """Tính tầng tối đa mà nhân vật có thể đạt tới ở cảnh giới hiện tại."""
    if realm_index >= len(REALMS):
        return 1

    realm = REALMS[realm_index]
    apt_rank = APTITUDES.get(aptitude_code, APTITUDES["ha"])["rank"]

    if realm["mode"] == "luyen_the":
        # Tầng 1-9 cho mọi người; Tầng 10 (Cực Cảnh) dành cho tư chất tốt từ Thượng (rank >= 2) trở lên
        return 10 if apt_rank >= 2 else 9

    if realm["mode"] == "truc_co":
        # Tầng 1-9 thường; 10 cho Cực (rank>=3); 11 cho Thiên (rank>=4); 12 cho Tiên (rank>=5)
        if apt_rank >= 5:
            return 12
        if apt_rank >= 4:
            return 11
        if apt_rank >= 3:
            return 10
        return 9

    if realm["mode"] == "kim_dan":
        # Giống Trúc Cơ, NHƯNG bị giới hạn bởi tầng Trúc Cơ đã đạt (Trúc Cơ 12 mới lên được Kim Đan 12!)
        if apt_rank >= 5:
            by_apt = 12
        elif apt_rank >= 4:
            by_apt = 11
        elif apt_rank >= 3:
            by_apt = 10
        else:
            by_apt = 9
        truc_co_cap = max(9, truc_co_peak or 9)
        return min(by_apt, truc_co_cap)

    return 4


def get_stage_label(realm_index: int, realm_stage: int) -> str:
    if realm_index >= len(REALMS):
        return "Vĩnh Hằng"
    mode = REALMS[realm_index]["mode"]
    stage = max(1, realm_stage)

    if mode == "luyen_the":
        return "Tầng 10 (Cực Cảnh)" if stage >= 10 else f"Tầng {stage}"
    if mode in ("truc_co", "kim_dan"):
        if stage == 10:
            return "Tầng 10 (Cực Cảnh)"
        if stage == 11:
            return "Tầng 11 (Thiên Cảnh)"
        if stage >= 12:
            return "Tầng 12 (Tiên Cảnh)"
        return f"Tầng {stage}"
    return STANDARD_STAGES[min(stage - 1, 3)]


def get_realm_display(realm_index: int, realm_stage: int) -> str:
    if realm_index >= len(REALMS):
        return "Cấp 30 · Đạo Tổ Vĩnh Hằng"
    realm = REALMS[realm_index]
    return f"Cấp {realm['level']} · {realm['name']} {get_stage_label(realm_index, realm_stage)}"


def calc_max_tu_vi(realm_index: int, realm_stage: int) -> int:
    idx = min(realm_index, len(REALMS) - 1)
    realm = REALMS[idx]
    base = realm["base_tu_vi"]
    stage = max(1, realm_stage)

    if realm["mode"] == "standard":
        mult = [1.0, 1.45, 2.0, 2.8][min(stage - 1, 3)]
        return int(base * mult)

    # Luyện Thể / Trúc Cơ / Kim Đan: tầng 10, 11, 12 (Cực/Thiên/Tiên) yêu cầu tu vi cao hơn hẳn
    extra_mult = 1.0 + (stage - 1) * 0.22
    if stage == 10:
        extra_mult *= 1.5
    elif stage == 11:
        extra_mult *= 2.1
    elif stage >= 12:
        extra_mult *= 3.0
    return int(base * extra_mult)


# ==============================================================================
# 4. HỆ THỐNG LUYỆN ĐAN (7 CẤP x 9 TINH, 6 PHẨM CHẤT ĐAN, DƯỢC LIỆU, LÒ LUYỆN)
# ==============================================================================
ALCHEMY_RANKS = [
    {"rank": 0, "name": "Phụ Trợ", "title": "Luyện Đan Phụ Trợ", "min_realm": 0},
    {"rank": 1, "name": "Học Đồ", "title": "Luyện Đan Học Đồ", "min_realm": 0},
    {"rank": 2, "name": "Đại Sư", "title": "Luyện Đan Đại Sư", "min_realm": 2},
    {"rank": 3, "name": "Tông Sư", "title": "Luyện Đan Tông Sư", "min_realm": 3},
    {"rank": 4, "name": "Đan Vương", "title": "Đan Vương", "min_realm": 5},
    {"rank": 5, "name": "Đan Thánh", "title": "Đan Thánh", "min_realm": 7},
    {"rank": 6, "name": "Đan Đế", "title": "Đan Đế", "min_realm": 9},
]

PILL_QUALITY_ORDER = ["ha", "trung", "thuong", "cuc", "thien", "tien"]

PILL_QUALITIES = {
    "ha": {"code": "ha", "name": "Hạ Phẩm", "color": "#94a3b8", "mult": 0.70, "impurity_min": 40, "impurity_max": 55},
    "trung": {"code": "trung", "name": "Trung Phẩm", "color": "#60a5fa", "mult": 1.00, "impurity_min": 24, "impurity_max": 36},
    "thuong": {"code": "thuong", "name": "Thượng Phẩm", "color": "#38d9a9", "mult": 1.35, "impurity_min": 12, "impurity_max": 20},
    "cuc": {"code": "cuc", "name": "Cực Phẩm", "color": "#c084fc", "mult": 1.75, "impurity_min": 5, "impurity_max": 10},
    "thien": {"code": "thien", "name": "Thiên Phẩm", "color": "#f59e0b", "mult": 2.30, "impurity_min": 1, "impurity_max": 3},
    "tien": {"code": "tien", "name": "Tiên Phẩm", "color": "#f472b6", "mult": 3.20, "impurity_min": 0, "impurity_max": 0},
}


def get_alchemy_title(rank: int, star: int) -> str:
    idx = min(max(0, rank), len(ALCHEMY_RANKS) - 1)
    st = min(max(1, star), 9)
    return f"{ALCHEMY_RANKS[idx]['name']} · {st} Tinh"


# ==============================================================================
# 5. TÔNG MÔN, VẠN BẢO CÁC (ĐAN DƯỢC, DƯỢC LIỆU, LÒ LUYỆN, PHÁP BẢO, CÔNG PHÁP), BÍ CẢNH
# ==============================================================================
SECTS = {
    "tan_tu": {
        "code": "tan_tu",
        "name": "Tán Tu (Tự Do)",
        "description": "Không ràng buộc tông môn, tự do hành tẩu tu chân giới.",
        "tu_vi_pct": 0,
        "atk_pct": 0,
        "def_pct": 0,
        "min_realm": 0,
    },
    "thanh_van": {
        "code": "thanh_van",
        "name": "Thanh Vân Môn",
        "description": "Chính đạo danh môn, linh mạch thượng hạng. +25% tốc độ tu luyện.",
        "tu_vi_pct": 25,
        "atk_pct": 5,
        "def_pct": 5,
        "min_realm": 0,
    },
    "van_kiem": {
        "code": "van_kiem",
        "name": "Vạn Kiếm Tông",
        "description": "Lấy kiếm nhập đạo, sát phạt quyết đoán. +30% Công Kích.",
        "tu_vi_pct": 10,
        "atk_pct": 30,
        "def_pct": 0,
        "min_realm": 0,
    },
    "dan_dinh": {
        "code": "dan_dinh",
        "name": "Đan Đỉnh Cốc",
        "description": "Tinh thông luyện đan dưỡng sinh. +20% Tu Luyện, +20% Phòng Thủ, +10% tỉ lệ Luyện Đan.",
        "tu_vi_pct": 20,
        "atk_pct": 0,
        "def_pct": 20,
        "min_realm": 1,
    },
    "huyen_am": {
        "code": "huyen_am",
        "name": "Huyền Âm Ma Giáo",
        "description": "Ma đạo bí truyền, hấp thu linh khí hung mãnh. +38% Tu Luyện, +25% Công Kích.",
        "tu_vi_pct": 38,
        "atk_pct": 25,
        "def_pct": -5,
        "min_realm": 2,
    },
    "thai_co_tien_cung": {
        "code": "thai_co_tien_cung",
        "name": "Thái Cổ Tiên Cung",
        "description": "Thánh địa thượng giới, chỉ thu nhận cao thủ Nguyên Anh trở lên. +55% Tu Luyện, +30% Công & Thủ.",
        "tu_vi_pct": 55,
        "atk_pct": 30,
        "def_pct": 30,
        "min_realm": 3,
    },
}

ITEMS = {
    # ================= ĐAN DƯỢC CHUYÊN BIỆT THEO CẢNH GIỚI =================
    "luyen_the_tan": {
        "code": "luyen_the_tan", "name": "Luyện Thể Tán", "type": "dan_duoc", "rarity": "Bậc 1 · Phụ Trợ",
        "price": 28, "desc": "Đan chuyên biệt Luyện Thể: +120 Tu Vi, rèn gân cốt.", "tu_vi": 120,
    },
    "hoi_xuan_dan": {
        "code": "hoi_xuan_dan", "name": "Hồi Xuân Đan", "type": "dan_duoc", "rarity": "Bậc 1 · Phụ Trợ",
        "price": 25, "desc": "Hồi đầy 100% Sinh Lực và +50 Thể Lực.", "heal_full": True, "stamina": 50,
    },
    "tu_khi_dan": {
        "code": "tu_khi_dan", "name": "Tụ Khí Đan", "type": "dan_duoc", "rarity": "Bậc 2 · Học Đồ",
        "price": 65, "desc": "Đan tụ linh khí: +300 Tu Vi.", "tu_vi": 300,
    },
    "truc_co_dan": {
        "code": "truc_co_dan", "name": "Trúc Cơ Đan", "type": "dan_duoc", "rarity": "Bậc 2 · Học Đồ",
        "price": 160, "desc": "Đan chuyên biệt Trúc Cơ: +650 Tu Vi và +15% tỉ lệ Đột Phá.", "tu_vi": 650, "breakthrough_bonus": 15,
    },
    "kim_nguyen_dan": {
        "code": "kim_nguyen_dan", "name": "Kim Nguyên Đan", "type": "dan_duoc", "rarity": "Bậc 3 · Đại Sư",
        "price": 540, "desc": "Đan chuyên biệt Kim Đan: +2.200 Tu Vi và +20% Đột Phá.", "tu_vi": 2200, "breakthrough_bonus": 20,
    },
    "huyet_khi_dan": {
        "code": "huyet_khi_dan", "name": "Huyết Khí Đại Đan", "type": "dan_duoc", "rarity": "Bậc 3 · Đại Sư",
        "price": 620, "desc": "Tăng vĩnh viễn +22 Công Kích, +120 Sinh Lực tối đa và hồi đầy HP.", "perm_atk": 22, "perm_hp": 120, "heal_full": True,
    },
    "nguyen_anh_dan": {
        "code": "nguyen_anh_dan", "name": "Nguyên Anh Tạo Hóa Đan", "type": "dan_duoc", "rarity": "Bậc 4 · Tông Sư",
        "price": 1650, "desc": "Đan chuyên biệt Nguyên Anh: +8.000 Tu Vi và +22% Đột Phá.", "tu_vi": 8000, "breakthrough_bonus": 22,
    },
    "hoa_than_linh_dan": {
        "code": "hoa_than_linh_dan", "name": "Hóa Thần Linh Đan", "type": "dan_duoc", "rarity": "Bậc 4 · Tông Sư",
        "price": 3200, "desc": "Đan chuyên biệt Hóa Thần: +20.000 Tu Vi và +25% Đột Phá.", "tu_vi": 20000, "breakthrough_bonus": 25,
    },
    "luyen_hu_dan": {
        "code": "luyen_hu_dan", "name": "Luyện Hư Phá Cảnh Đan", "type": "dan_duoc", "rarity": "Bậc 5 · Đan Vương",
        "price": 7500, "desc": "Đan chuyên biệt Luyện Hư: +55.000 Tu Vi và +28% Đột Phá.", "tu_vi": 55000, "breakthrough_bonus": 28,
    },
    "hop_the_than_dan": {
        "code": "hop_the_than_dan", "name": "Hợp Thể Thần Đan", "type": "dan_duoc", "rarity": "Bậc 5 · Đan Vương",
        "price": 16000, "desc": "Đan chuyên biệt Hợp Thể: +140.000 Tu Vi và +30% Đột Phá.", "tu_vi": 140000, "breakthrough_bonus": 30,
    },
    "dai_thua_tien_dan": {
        "code": "dai_thua_tien_dan", "name": "Đại Thừa Tiên Đan", "type": "dan_duoc", "rarity": "Bậc 6 · Đan Thánh",
        "price": 38000, "desc": "Đan chuyên biệt Đại Thừa: +380.000 Tu Vi và +32% Đột Phá.", "tu_vi": 380000, "breakthrough_bonus": 32,
    },
    "do_kiep_dan": {
        "code": "do_kiep_dan", "name": "Độ Kiếp Thần Đan", "type": "dan_duoc", "rarity": "Bậc 6 · Đan Thánh",
        "price": 85000, "desc": "Đan chuyên biệt Độ Kiếp: +900.000 Tu Vi và +38% vượt Thiên Kiếp.", "tu_vi": 900000, "breakthrough_bonus": 38,
    },
    "cuu_chuyen_tien_dan": {
        "code": "cuu_chuyen_tien_dan", "name": "Cửu Chuyển Kim Tiên Đan", "type": "dan_duoc", "rarity": "Bậc 7 · Đan Đế",
        "price": 220000, "desc": "Tiên đan thượng giới: +2.500.000 Tu Vi và +45% Đột Phá.", "tu_vi": 2500000, "breakthrough_bonus": 45,
    },
    "hon_don_dao_dan": {
        "code": "hon_don_dao_dan", "name": "Hỗn Độn Đạo Đan", "type": "dan_duoc", "dan_group": "tu_vi", "rarity": "Bậc 7 · Đan Đế",
        "price": 650000, "desc": "Thần đan chí tôn: +8.000.000 Tu Vi và +55% Đột Phá.", "tu_vi": 8000000, "breakthrough_bonus": 55,
    },

    # --- Nhóm 2: Đan Chữa Thương (nhiều cấp bậc) ---
    "sinh_co_ngoc_lo_dan": {
        "code": "sinh_co_ngoc_lo_dan", "name": "Sinh Cơ Ngọc Lộ Đan", "type": "dan_duoc", "dan_group": "chua_thuong", "rarity": "Bậc 3 · Đại Sư",
        "price": 420, "desc": "Chữa thương trung cấp: Hồi 100% HP, 100% Thể Lực và giải trừ trạng thái Suy Yếu!",
        "heal_full": True, "stamina_full": True, "cure_debuff": True,
    },
    "cuu_chuyen_hoan_hon_dan": {
        "code": "cuu_chuyen_hoan_hon_dan", "name": "Cửu Chuyển Hoàn Hồn Đan", "type": "dan_duoc", "dan_group": "chua_thuong", "rarity": "Bậc 6 · Đan Thánh",
        "price": 45000, "desc": "Chữa thương thần phẩm: Hồi đầy HP & Thể Lực, giải Suy Yếu và tăng vĩnh viễn +800 HP tối đa!",
        "heal_full": True, "stamina_full": True, "cure_debuff": True, "perm_hp": 800,
    },

    # --- Nhóm 3: Đan Ngộ Đạo (chỉ có ở bậc cao) ---
    "ngo_dao_tra_dan": {
        "code": "ngo_dao_tra_dan", "name": "Ngộ Đạo Cổ Trà Đan", "type": "dan_duoc", "dan_group": "ngo_dao", "rarity": "Bậc 5 · Đan Vương",
        "price": 12000, "desc": "Ngộ Đạo bậc cao: x2 tốc độ Tu Luyện trong 10 lượt tiếp theo + +15% Đột Phá.",
        "enlightenment_turns": 10, "enlightenment_mult": 200, "breakthrough_bonus": 15,
    },
    "thien_dao_ngo_tam_dan": {
        "code": "thien_dao_ngo_tam_dan", "name": "Thiên Đạo Ngộ Tâm Đan", "type": "dan_duoc", "dan_group": "ngo_dao", "rarity": "Bậc 7 · Đan Đế",
        "price": 320000, "desc": "Đại Ngộ Đạo chí tôn: x3 tốc độ Tu Luyện trong 15 lượt + +30% Đột Phá.",
        "enlightenment_turns": 15, "enlightenment_mult": 300, "breakthrough_bonus": 30,
    },

    # --- Nhóm 4: Đan Tăng Thần Thức (Nguyên Anh trở lên mới luyện & dùng được!) ---
    "dinh_than_dan": {
        "code": "dinh_than_dan", "name": "Định Thần Linh Đan", "type": "dan_duoc", "dan_group": "than_thuc", "rarity": "Bậc 4 · Tông Sư",
        "price": 2400, "min_realm_use": 3,
        "desc": "Yêu cầu Nguyên Anh+: Tăng vĩnh viễn +25 Thần Thức (tăng Bạo Kích & kháng Đan Lôi Kiếp).",
        "perm_than_thuc": 25,
    },
    "thai_thanh_than_thuc_dan": {
        "code": "thai_thanh_than_thuc_dan", "name": "Thái Thanh Thần Thức Đan", "type": "dan_duoc", "dan_group": "than_thuc", "rarity": "Bậc 6 · Đan Thánh",
        "price": 52000, "min_realm_use": 3,
        "desc": "Yêu cầu Nguyên Anh+: Tăng vĩnh viễn +85 Thần Thức, thần niệm bao phủ vạn dặm!",
        "perm_than_thuc": 85,
    },

    # --- Nhóm 5: Đan Tăng Cường Thể Chất ---
    "tay_tuy_dan": {
        "code": "tay_tuy_dan", "name": "Tẩy Tủy Phạt Mao Đan", "type": "dan_duoc", "dan_group": "the_chat", "rarity": "Bậc 2 · Học Đồ",
        "price": 180, "desc": "Tẩy tủy rèn cốt: tăng vĩnh viễn +100 HP tối đa, +8 Phòng Thủ, +6 Công Kích.",
        "perm_hp": 100, "perm_def": 8, "perm_atk": 6,
    },
    "long_tuong_luyen_the_dan": {
        "code": "long_tuong_luyen_the_dan", "name": "Long Tượng Luyện Thể Đan", "type": "dan_duoc", "dan_group": "the_chat", "rarity": "Bậc 5 · Đan Vương",
        "price": 14000, "desc": "Thể chất long tượng: tăng vĩnh viễn +600 HP tối đa, +60 Phòng Thủ, +55 Công Kích.",
        "perm_hp": 600, "perm_def": 60, "perm_atk": 55,
    },

    # --- Nhóm 6: Đan Tăng Lực Chiến Tạm Thời (CÓ TÁC DỤNG PHỤ!) ---
    "cuong_bao_huyet_dan": {
        "code": "cuong_bao_huyet_dan", "name": "Cuồng Bạo Huyết Đan", "type": "dan_duoc", "dan_group": "luc_chien", "rarity": "Bậc 3 · Đại Sư",
        "price": 380,
        "desc": "Tăng +45% Công Kích trong 3 trận Bí Cảnh! Tác dụng phụ: mất 25% HP ngay và Suy Yếu (-25% Công/Thủ) 2 trận sau đó.",
        "temp_atk_pct": 45, "temp_buff_battles": 3, "hp_cost_pct": 25, "side_debuff_battles": 2, "side_debuff_pct": 25,
    },
    "thien_ma_giai_the_dan": {
        "code": "thien_ma_giai_the_dan", "name": "Thiên Ma Giải Thể Đan", "type": "dan_duoc", "dan_group": "luc_chien", "rarity": "Bậc 5 · Đan Vương",
        "price": 9500,
        "desc": "Bộc phát +85% Công Kích trong 3 trận Bí Cảnh! Tác dụng phụ: mất 40% HP ngay và Suy Yếu (-30% Công/Thủ) 3 trận sau đó.",
        "temp_atk_pct": 85, "temp_buff_battles": 3, "hp_cost_pct": 40, "side_debuff_battles": 3, "side_debuff_pct": 30,
    },

    # --- Nhóm 7: Đan Đặc Biệt (dành riêng cho Công Pháp Đặc Biệt!) ---
    "thai_thanh_thanh_tam_dan": {
        "code": "thai_thanh_thanh_tam_dan", "name": "Thái Thanh Thanh Tâm Đan", "type": "dan_duoc", "dan_group": "dac_biet", "rarity": "Bậc 4 · Tông Sư",
        "price": 3600, "required_cong_phap": "thai_thanh_tam_phap",
        "desc": "Đan đặc biệt (chỉ dùng khi trang bị [Thái Thanh Tâm Pháp]): +12.000 Tu Vi, +30 Thần Thức, +20% Đột Phá.",
        "tu_vi": 12000, "perm_than_thuc": 30, "breakthrough_bonus": 20,
    },
    "kiem_tam_thong_minh_dan": {
        "code": "kiem_tam_thong_minh_dan", "name": "Kiếm Tâm Thông Minh Đan", "type": "dan_duoc", "dan_group": "dac_biet", "rarity": "Bậc 4 · Tông Sư",
        "price": 3800, "required_cong_phap": "cuu_thien_kiem_quyet",
        "desc": "Đan đặc biệt (chỉ dùng khi trang bị [Cửu Thiên Kiếm Quyết]): tăng vĩnh viễn +90 Công Kích & +20 Thần Thức!",
        "perm_atk": 90, "perm_than_thuc": 20,
    },
    "hon_don_nguyen_khi_dan": {
        "code": "hon_don_nguyen_khi_dan", "name": "Hỗn Độn Nguyên Khí Đan", "type": "dan_duoc", "dan_group": "dac_biet", "rarity": "Bậc 6 · Đan Thánh",
        "price": 68000, "required_cong_phap": "hon_don_tien_kinh",
        "desc": "Đan đặc biệt (chỉ dùng khi trang bị [Hỗn Độn Tiên Kinh]): +500.000 Tu Vi, +120 Công, +120 Thủ, +50 Thần Thức vĩnh viễn!",
        "tu_vi": 500000, "perm_atk": 120, "perm_def": 120, "perm_than_thuc": 50,
    },

    # ================= NGUYÊN VẬT LIỆU (DƯỢC LIỆU 7 BẬC) =================
    "linh_thao": {"code": "linh_thao", "name": "Thanh Linh Thảo", "type": "nguyen_lieu", "rarity": "Dược Bậc 1", "price": 8, "desc": "Dược liệu bậc 1 dùng luyện Luyện Thể Tán, Hồi Xuân Đan."},
    "huyet_sam": {"code": "huyet_sam", "name": "Huyết Sâm Rừng", "type": "nguyen_lieu", "rarity": "Dược Bậc 1", "price": 10, "desc": "Dược liệu bậc 1 bổ khí huyết, luyện Hồi Xuân & Tụ Khí Đan."},
    "tu_linh_hoa": {"code": "tu_linh_hoa", "name": "Tụ Linh Hoa", "type": "nguyen_lieu", "rarity": "Dược Bậc 2", "price": 22, "desc": "Dược liệu bậc 2 dùng luyện Tụ Khí Đan & Trúc Cơ Đan."},
    "ngoc_tuy_chi": {"code": "ngoc_tuy_chi", "name": "Ngọc Tủy Chi", "type": "nguyen_lieu", "rarity": "Dược Bậc 2", "price": 35, "desc": "Linh chi bậc 2 kết tinh linh khí, nguyên liệu chính Trúc Cơ Đan."},
    "hoa_duong_qua": {"code": "hoa_duong_qua", "name": "Hỏa Dương Quả", "type": "nguyen_lieu", "rarity": "Dược Bậc 3", "price": 95, "desc": "Linh quả bậc 3 dùng luyện Kim Nguyên Đan & Huyết Khí Đại Đan."},
    "kim_linh_can": {"code": "kim_linh_can", "name": "Kim Linh Căn Thảo", "type": "nguyen_lieu", "rarity": "Dược Bậc 3", "price": 120, "desc": "Dược liệu bậc 3 chứa kim tinh thuần túy, luyện đan Đại Sư."},
    "u_minh_lien": {"code": "u_minh_lien", "name": "U Minh Thánh Liên", "type": "nguyen_lieu", "rarity": "Dược Bậc 4", "price": 320, "desc": "Thánh liên bậc 4 dùng luyện Nguyên Anh & Hóa Thần Đan."},
    "thien_tinh_thao": {"code": "thien_tinh_thao", "name": "Thiên Tinh Thảo", "type": "nguyen_lieu", "rarity": "Dược Bậc 4", "price": 460, "desc": "Tinh thảo bậc 4 hấp thu tinh quang, nguyên liệu Tông Sư."},
    "long_huyet_hoa": {"code": "long_huyet_hoa", "name": "Long Huyết Yêu Hoa", "type": "nguyen_lieu", "rarity": "Dược Bậc 5", "price": 1400, "desc": "Linh hoa bậc 5 nhiễm long huyết, nguyên liệu Đan Vương."},
    "thai_at_moc": {"code": "thai_at_moc", "name": "Thái Ất Linh Mộc", "type": "nguyen_lieu", "rarity": "Dược Bậc 5", "price": 2200, "desc": "Thần mộc bậc 5 dùng luyện Luyện Hư & Hợp Thể Thần Đan."},
    "phuong_hoang_chi": {"code": "phuong_hoang_chi", "name": "Phượng Hoàng Thần Chi", "type": "nguyen_lieu", "rarity": "Dược Bậc 6", "price": 6800, "desc": "Thần dược bậc 6 dùng luyện Đại Thừa & Độ Kiếp Thần Đan."},
    "loi_van_qua": {"code": "loi_van_qua", "name": "Lôi Vân Đạo Quả", "type": "nguyen_lieu", "rarity": "Dược Bậc 6", "price": 11000, "desc": "Đạo quả bậc 6 sinh ra giữa thiên lôi, nguyên liệu Đan Thánh."},
    "hon_don_lien": {"code": "hon_don_lien", "name": "Hỗn Độn Thanh Liên", "type": "nguyen_lieu", "rarity": "Dược Bậc 7", "price": 38000, "desc": "Tiên dược bậc 7 truyền thuyết, nguyên liệu Đan Đế."},
    "tien_tuy_tinh": {"code": "tien_tuy_tinh", "name": "Tiên Tủy Tinh Hoa", "type": "nguyen_lieu", "rarity": "Dược Bậc 7", "price": 65000, "desc": "Tinh hoa tiên giới bậc 7 dùng luyện Hỗn Độn Đạo Đan."},

    # ================= LÒ LUYỆN ĐAN (MUA HOẶC TỰ RÈN Ở LUYỆN KHÍ) =================
    "lo_dat_nung": {
        "code": "lo_dat_nung", "name": "Thổ Nê Đan Lô", "type": "lo_luyen", "rarity": "Phàm Phẩm",
        "price": 40, "furnace_tier": 1, "rate_bonus": 6, "quality_bonus": 0, "thunder_resist": 0,
        "desc": "Lò luyện đan cơ bản (+6% thành đan). Bắt buộc trang bị lò để luyện đan!",
    },
    "lo_thanh_dong": {
        "code": "lo_thanh_dong", "name": "Thanh Đồng Đan Lô", "type": "lo_luyen", "rarity": "Linh Phẩm",
        "price": 220, "furnace_tier": 2, "rate_bonus": 14, "quality_bonus": 12, "thunder_resist": 10,
        "desc": "Đan lô thanh đồng khắc trận văn (+14% thành đan, +12% phẩm chất cao, +10% kháng Đan Lôi).",
    },
    "lo_huyen_hoa": {
        "code": "lo_huyen_hoa", "name": "Huyền Hỏa Đan Đỉnh", "type": "lo_luyen", "rarity": "Bảo Phẩm",
        "price": 1200, "furnace_tier": 3, "rate_bonus": 22, "quality_bonus": 25, "thunder_resist": 22,
        "desc": "Bảo đỉnh tụ huyền hỏa (+22% thành đan, +25% phẩm chất cao, +22% kháng Đan Lôi).",
    },
    "lo_bat_quai": {
        "code": "lo_bat_quai", "name": "Bát Quái Tử Kim Lô", "type": "lo_luyen", "rarity": "Tiên Phẩm",
        "price": 6500, "furnace_tier": 4, "rate_bonus": 30, "quality_bonus": 40, "thunder_resist": 38,
        "desc": "Tiên lô bát quái (+30% thành đan, +40% phẩm chất cao, +38% kháng Đan Lôi).",
    },
    "lo_hon_don": {
        "code": "lo_hon_don", "name": "Hỗn Độn Càn Khôn Đỉnh", "type": "lo_luyen", "rarity": "Thần Phẩm",
        "price": 32000, "furnace_tier": 5, "rate_bonus": 40, "quality_bonus": 60, "thunder_resist": 58,
        "desc": "Thần đỉnh thượng cổ (+40% thành đan, +60% phẩm chất cao, +58% kháng Đan Lôi).",
    },

    # ================= PHÁP BẢO & CÔNG PHÁP =================
    "thanh_phong_kiem": {
        "code": "thanh_phong_kiem", "name": "Thanh Phong Kiếm", "type": "phap_bao", "rarity": "Phàm Phẩm",
        "price": 80, "desc": "Pháp bảo sơ cấp. +20 Công Kích.", "atk": 20, "defense": 0, "hp": 0,
    },
    "huyen_thiet_giap": {
        "code": "huyen_thiet_giap", "name": "Huyền Thiết Hộ Giáp", "type": "phap_bao", "rarity": "Linh Phẩm",
        "price": 180, "desc": "Giáp rèn từ huyền thiết. +18 Phòng Thủ, +120 Sinh Lực.", "atk": 0, "defense": 18, "hp": 120,
    },
    "tu_quang_kiem": {
        "code": "tu_quang_kiem", "name": "Tử Quang Phi Kiếm", "type": "phap_bao", "rarity": "Bảo Phẩm",
        "price": 720, "desc": "Phi kiếm thượng phẩm. +95 Công Kích, +25 Phòng Thủ, +180 Sinh Lực.", "atk": 95, "defense": 25, "hp": 180,
    },
    "tru_tien_kiem": {
        "code": "tru_tien_kiem", "name": "Tru Tiên Cổ Kiếm", "type": "phap_bao", "rarity": "Tiên Phẩm",
        "price": 4500, "desc": "Thượng cổ thần binh. +450 Công Kích, +150 Phòng Thủ, +1.000 Sinh Lực.", "atk": 450, "defense": 150, "hp": 1000,
    },
    "dan_dien_quyet": {
        "code": "dan_dien_quyet", "name": "Dẫn Khí Nhập Thể Quyết", "type": "cong_phap", "rarity": "Phàm Phẩm",
        "price": 95, "desc": "Công pháp cơ bản. +30% tốc độ Tu Luyện.", "tu_vi_pct": 30,
    },
    "thai_thanh_tam_phap": {
        "code": "thai_thanh_tam_phap", "name": "Thái Thanh Tâm Pháp", "type": "cong_phap", "rarity": "Bảo Phẩm",
        "price": 850, "desc": "Tâm pháp thượng thừa. +75% tốc độ Tu Luyện, +40 Công Kích. (Dùng được Thái Thanh Thanh Tâm Đan)", "tu_vi_pct": 75, "atk": 40,
    },
    "cuu_thien_kiem_quyet": {
        "code": "cuu_thien_kiem_quyet", "name": "Cửu Thiên Kiếm Quyết", "type": "cong_phap", "rarity": "Bảo Phẩm",
        "price": 980, "desc": "Kiếm quyết tuyệt học. +55% tốc độ Tu Luyện, +80 Công Kích. (Dùng được Kiếm Tâm Thông Minh Đan)", "tu_vi_pct": 55, "atk": 80,
    },
    "hon_don_tien_kinh": {
        "code": "hon_don_tien_kinh", "name": "Hỗn Độn Tiên Kinh", "type": "cong_phap", "rarity": "Tiên Phẩm",
        "price": 5000, "desc": "Tiên kinh thất truyền. +180% tốc độ Tu Luyện, +220 Công, +220 Thủ. (Dùng được Hỗn Độn Nguyên Khí Đan)", "tu_vi_pct": 180, "atk": 220, "defense": 220,
    },
}

DUNGEONS = [
    {
        "code": "hac_phong_lam",
        "name": "Hắc Phong Lâm",
        "recommended_realm": 0,
        "stamina_cost": 15,
        "desc": "Rừng rậm yêu thú sơ cấp — hay rơi dược liệu Bậc 1 (Thanh Linh Thảo, Huyết Sâm Rừng).",
        "herb_drops": ["linh_thao", "huyet_sam"],
        "monsters": [
            {"name": "U Lang Yêu Thú", "hp": 85, "atk": 14, "defense": 4, "tu_vi": 50, "linh_thach": 24, "drop": "luyen_the_tan"},
            {"name": "Hắc Hùng Tinh", "hp": 140, "atk": 21, "defense": 8, "tu_vi": 75, "linh_thach": 38, "drop": "hoi_xuan_dan"},
        ],
    },
    {
        "code": "u_minh_coc",
        "name": "U Minh Cốc",
        "recommended_realm": 1,
        "stamina_cost": 20,
        "desc": "Thung lũng âm khí dày đặc — hay rơi dược liệu Bậc 2 (Tụ Linh Hoa, Ngọc Tủy Chi).",
        "herb_drops": ["tu_linh_hoa", "ngoc_tuy_chi"],
        "monsters": [
            {"name": "Bạch Cốt Âm Hồn", "hp": 320, "atk": 48, "defense": 18, "tu_vi": 190, "linh_thach": 85, "drop": "truc_co_dan"},
            {"name": "Huyết Bức Vương", "hp": 440, "atk": 62, "defense": 26, "tu_vi": 260, "linh_thach": 120, "drop": "huyen_thiet_giap"},
        ],
    },
    {
        "code": "hoa_diem_son",
        "name": "Hỏa Diễm Sơn",
        "recommended_realm": 2,
        "stamina_cost": 25,
        "desc": "Núi lửa địa tâm — hay rơi dược liệu Bậc 3 (Hỏa Dương Quả, Kim Linh Căn Thảo).",
        "herb_drops": ["hoa_duong_qua", "kim_linh_can"],
        "monsters": [
            {"name": "Xích Hỏa Linh Thú", "hp": 900, "atk": 115, "defense": 48, "tu_vi": 620, "linh_thach": 260, "drop": "kim_nguyen_dan"},
            {"name": "Địa Tâm Viêm Ma", "hp": 1250, "atk": 150, "defense": 65, "tu_vi": 880, "linh_thach": 360, "drop": "tu_quang_kiem"},
        ],
    },
    {
        "code": "co_tien_phe_tich",
        "name": "Cổ Tiên Phế Tích",
        "recommended_realm": 3,
        "stamina_cost": 30,
        "desc": "Di tích thượng cổ — hay rơi dược liệu Bậc 4 (U Minh Thánh Liên, Thiên Tinh Thảo).",
        "herb_drops": ["u_minh_lien", "thien_tinh_thao"],
        "monsters": [
            {"name": "Khôi Lỗi Cổ Đại", "hp": 2600, "atk": 290, "defense": 130, "tu_vi": 2200, "linh_thach": 850, "drop": "nguyen_anh_dan"},
            {"name": "Hư Không Kiếm Hồn", "hp": 3800, "atk": 390, "defense": 180, "tu_vi": 3400, "linh_thach": 1250, "drop": "tru_tien_kiem"},
        ],
    },
    {
        "code": "cuu_thien_loi_vuc",
        "name": "Cửu Thiên Lôi Vực",
        "recommended_realm": 5,
        "stamina_cost": 35,
        "desc": "Cấm địa lôi đình — hay rơi dược liệu Bậc 5 & 6 (Long Huyết Yêu Hoa, Thái Ất Linh Mộc, Lôi Vân Đạo Quả).",
        "herb_drops": ["long_huyet_hoa", "thai_at_moc", "phuong_hoang_chi", "loi_van_qua"],
        "monsters": [
            {"name": "Thiên Lôi Thần Thú", "hp": 16000, "atk": 1600, "defense": 750, "tu_vi": 18000, "linh_thach": 4200, "drop": "do_kiep_dan"},
            {"name": "Lôi Đế Tàn Hồn", "hp": 24000, "atk": 2300, "defense": 1100, "tu_vi": 28000, "linh_thach": 6500, "drop": "hon_don_tien_kinh"},
        ],
    },
    {
        "code": "hon_don_tien_vuc",
        "name": "Hỗn Độn Tiên Vực",
        "recommended_realm": 9,
        "stamina_cost": 40,
        "desc": "Thượng giới tiên địa — nơi sinh trưởng dược liệu Bậc 7 (Hỗn Độn Thanh Liên, Tiên Tủy Tinh Hoa).",
        "herb_drops": ["hon_don_lien", "tien_tuy_tinh"],
        "monsters": [
            {"name": "Hỗn Độn Thần Thú", "hp": 95000, "atk": 9200, "defense": 4500, "tu_vi": 180000, "linh_thach": 28000, "drop": "cuu_chuyen_tien_dan"},
            {"name": "Cổ Tiên Thủ Vệ", "hp": 160000, "atk": 14500, "defense": 7200, "tu_vi": 320000, "linh_thach": 48000, "drop": "hon_don_dao_dan"},
        ],
    },
]
