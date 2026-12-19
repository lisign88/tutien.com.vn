"""Nhánh con trong Động Phủ: Luyện Võ (42 Bí Kíp: Công Pháp · Võ Học · Pháp Thuật · Thần Thông; 4 Tác Dụng: Đánh Nhau, Phòng Thủ, Thân Pháp, Bảo Mệnh)."""

import json
import random
from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_log
from backend.core.world_data import PILL_QUALITIES, REALMS, SECTS

MARTIAL_TYPES = {
    "cong_phap": "📖 Công Pháp",
    "vo_hoc": "🥋 Võ Học",
    "phap_thuat": "🔮 Pháp Thuật",
    "than_thong": "⚡ Thần Thông",
}

MARTIAL_ROLES = {
    "tu_luyen": "✨ Tu Luyện",
    "tan_cong": "⚔️ Đánh Nhau",
    "phong_thu": "🛡️ Phòng Thủ",
    "than_phap": "💨 Thân Pháp",
    "bao_menh": "💎 Bảo Mệnh",
}

# 42 Bí Kíp phong phú chia đầy đủ theo Loại & Tác Dụng
MARTIAL_CATALOG = {
    # ==================== 1. CÔNG PHÁP (12 BỘ: 5 LUYỆN KHÍ · 4 LUYỆN THỂ · 3 SONG TU) ====================
    "tan_tu_khi_quyet": {
        "code": "tan_tu_khi_quyet", "name": "Tán Tu Dẫn Khí Quyết", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Khí (Dễ)", "quality": "ha", "source": "tan_tu", "sect": None,
        "learn_cost": 0, "difficulty": 1.0, "min_realm": 0,
        "tu_vi_pct": 18, "atk_bonus": 4, "def_bonus": 2, "hp_bonus": 20,
        "desc": "Công pháp Luyện Khí cơ bản của Tán Tu, dễ luyện nhất. Có thể kết hợp cùng Công Pháp Luyện Thể!",
    },
    "thiet_bo_sam_noi_cong": {
        "code": "thiet_bo_sam_noi_cong", "name": "Thiết Bố Sam Luyện Thể Quyết", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Thể (Cơ bản)", "quality": "ha", "source": "tan_tu", "sect": None,
        "learn_cost": 0, "difficulty": 1.15, "min_realm": 0,
        "tu_vi_pct": 10, "atk_bonus": 5, "def_bonus": 9, "hp_bonus": 70,
        "desc": "Công pháp Luyện Thể miễn phí của Tán Tu — kết hợp ngay với Tán Tu Dẫn Khí Quyết để kích hoạt Song Tu Thể-Khí!",
    },
    "bich_hai_trieu_sinh": {
        "code": "bich_hai_trieu_sinh", "name": "Bích Hải Triều Sinh Công", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Khí (Dễ)", "quality": "trung", "source": "shop_or_drop", "sect": None,
        "learn_cost": 110, "difficulty": 1.1, "min_realm": 0,
        "tu_vi_pct": 30, "atk_bonus": 8, "def_bonus": 8, "hp_bonus": 60,
        "desc": "Công pháp Luyện Khí thủy hệ, linh khí cuồn cuộn như sóng biển.",
    },
    "huyen_thiet_the_cong": {
        "code": "huyen_thiet_the_cong", "name": "Huyền Thiết Luyện Thể Công", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Thể (Trung bình)", "quality": "trung", "source": "shop_or_drop", "sect": None,
        "learn_cost": 120, "difficulty": 1.35, "min_realm": 0,
        "tu_vi_pct": 14, "atk_bonus": 10, "def_bonus": 16, "hp_bonus": 130,
        "desc": "Công pháp chuyên Luyện Thể, rèn gân cốt cực khỏe, tăng mạnh Phòng Thủ & HP.",
    },
    "thanh_van_khi_kinh": {
        "code": "thanh_van_khi_kinh", "name": "Thanh Vân Dẫn Khí Kinh", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Khí (Dễ)", "quality": "thuong", "source": "sect", "sect": "thanh_van",
        "learn_cost": 80, "difficulty": 1.15, "min_realm": 0,
        "tu_vi_pct": 44, "atk_bonus": 12, "def_bonus": 10, "hp_bonus": 80,
        "desc": "Trấn phái Luyện Khí của Thanh Vân Môn, tốc độ hấp thu linh khí vượt trội.",
    },
    "dan_hoa_duong_than": {
        "code": "dan_hoa_duong_than", "name": "Đan Hỏa Dưỡng Thân Công", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Thể (Trung bình)", "quality": "thuong", "source": "sect", "sect": "dan_dinh",
        "learn_cost": 150, "difficulty": 1.4, "min_realm": 1,
        "tu_vi_pct": 32, "atk_bonus": 15, "def_bonus": 30, "hp_bonus": 280,
        "desc": "Công pháp Luyện Thể của Đan Đỉnh Cốc, lấy đan hỏa tôi luyện nhục thân.",
    },
    "huyen_am_thon_thien": {
        "code": "huyen_am_thon_thien", "name": "Huyền Âm Thôn Thiên Quyết", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Khí (Dễ)", "quality": "cuc", "source": "sect", "sect": "huyen_am",
        "learn_cost": 320, "difficulty": 1.25, "min_realm": 2,
        "tu_vi_pct": 68, "atk_bonus": 45, "def_bonus": 10, "hp_bonus": 150,
        "desc": "Ma công Luyện Khí thượng thừa của Huyền Âm Ma Giáo, hấp thu linh khí hung mãnh.",
    },
    "bat_diet_kim_than": {
        "code": "bat_diet_kim_than", "name": "Bất Diệt Kim Thân Quyết", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Thể (Khó)", "quality": "cuc", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.75, "min_realm": 2,
        "tu_vi_pct": 40, "atk_bonus": 42, "def_bonus": 68, "hp_bonus": 650,
        "desc": "Cực phẩm Luyện Thể đoạt tại Bí Cảnh hoặc Tự Ngộ, luyện thành kim thân đao thương bất nhập!",
    },
    "am_duong_hon_nguyen": {
        "code": "am_duong_hon_nguyen", "name": "Âm Dương Hỗn Nguyên Quyết", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Song Tu Thể-Khí (Hiếm)", "quality": "cuc", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.95, "min_realm": 1,
        "tu_vi_pct": 62, "atk_bonus": 45, "def_bonus": 45, "hp_bonus": 420,
        "desc": "Song Tu Thể-Khí cực phẩm, âm dương điều hòa giúp cả linh khí lẫn thể phách cùng thăng hoa.",
    },
    "cuu_chuyen_huyen_cong": {
        "code": "cuu_chuyen_huyen_cong", "name": "Cửu Chuyển Huyền Công", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Luyện Khí (Thượng thừa)", "quality": "thien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.85, "min_realm": 3,
        "tu_vi_pct": 115, "atk_bonus": 70, "def_bonus": 40, "hp_bonus": 480,
        "desc": "Thiên phẩm Luyện Khí thượng cổ, cửu chuyển thành tiên!",
    },
    "thai_co_the_khi_kinh": {
        "code": "thai_co_the_khi_kinh", "name": "Thái Cổ Thể Khí Song Tu Kinh", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Song Tu Thể-Khí (Hiếm · Khó)", "quality": "thien", "source": "comprehend_or_sect", "sect": "thai_co_tien_cung",
        "learn_cost": 0, "difficulty": 2.2, "min_realm": 2,
        "tu_vi_pct": 95, "atk_bonus": 85, "def_bonus": 75, "hp_bonus": 700,
        "desc": "Công pháp Song Tu cả Luyện Thể lẫn Luyện Khí cực hiếm! Rất khó luyện nhưng tăng toàn diện vượt bậc.",
    },
    "vo_cuc_song_tu_chan_kinh": {
        "code": "vo_cuc_song_tu_chan_kinh", "name": "Vô Cực Đạo Thể Chân Kinh", "mtype": "cong_phap", "role": "tu_luyen",
        "subtype": "Song Tu Thể-Khí (Cực Hiếm · Rất Khó)", "quality": "tien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.8, "min_realm": 3,
        "tu_vi_pct": 150, "atk_bonus": 160, "def_bonus": 150, "hp_bonus": 1500,
        "desc": "Tiên kinh Song Tu Thể-Khí chỉ có thể Tự Ngộ hoặc gặp Kỳ Ngộ! Vô địch đồng cảnh.",
    },

    # ==================== 2. VÕ HỌC (11 BỘ — ĐỦ 4 TÁC DỤNG · VÔ HẠN TẦNG VÕ Ý!) ====================
    # --- Đánh nhau ---
    "bat_cuc_quyen": {
        "code": "bat_cuc_quyen", "name": "Bát Cực Quyền", "mtype": "vo_hoc", "role": "tan_cong",
        "subtype": "Đánh Nhau · Vô Hạn Tầng", "quality": "ha", "source": "tan_tu", "sect": None,
        "learn_cost": 0, "difficulty": 1.0, "min_realm": 0,
        "atk_bonus": 8, "def_bonus": 4, "skill_dmg_pct": 120,
        "desc": "Võ học Tán Tu. Luyện đạt 100% đột phá Tầng Võ Ý KHÔNG GIỚI HẠN, đánh vượt lên cả cảnh giới cao!",
    },
    "tat_phong_dao_phap": {
        "code": "tat_phong_dao_phap", "name": "Tật Phong Đao Pháp", "mtype": "vo_hoc", "role": "tan_cong",
        "subtype": "Đánh Nhau · Vô Hạn Tầng", "quality": "trung", "source": "shop_or_drop", "sect": None,
        "learn_cost": 110, "difficulty": 1.2, "min_realm": 0,
        "atk_bonus": 18, "def_bonus": 6, "skill_dmg_pct": 132,
        "desc": "Đao pháp tốc độ cao, chém liên hoàn sát thương sắc bén!",
    },
    "van_kiem_quy_tong": {
        "code": "van_kiem_quy_tong", "name": "Vạn Kiếm Quy Tông Kiếm Pháp", "mtype": "vo_hoc", "role": "tan_cong",
        "subtype": "Đánh Nhau · Vô Hạn Tầng", "quality": "thuong", "source": "sect", "sect": "van_kiem",
        "learn_cost": 90, "difficulty": 1.35, "min_realm": 0,
        "atk_bonus": 32, "def_bonus": 8, "skill_dmg_pct": 144,
        "desc": "Tuyệt kỹ Vạn Kiếm Tông. Càng luyện nhiều tầng Võ Ý, kiếm khí càng sắc bén vô song!",
    },
    "hang_long_chuong": {
        "code": "hang_long_chuong", "name": "Hàng Long Phá Thiên Chưởng", "mtype": "vo_hoc", "role": "tan_cong",
        "subtype": "Đánh Nhau · Vô Hạn Tầng", "quality": "cuc", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.6, "min_realm": 1,
        "atk_bonus": 55, "def_bonus": 22, "skill_dmg_pct": 158,
        "desc": "Cực phẩm chưởng pháp đoạt từ Bí Cảnh hoặc Tự Ngộ. Uy lực long ngâm chấn thiên!",
    },
    "toai_tinh_quyen_y": {
        "code": "toai_tinh_quyen_y", "name": "Toái Tinh Quyền Ý", "mtype": "vo_hoc", "role": "tan_cong",
        "subtype": "Đánh Nhau · Vô Hạn Tầng", "quality": "thien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.0, "min_realm": 2,
        "atk_bonus": 95, "def_bonus": 40, "skill_dmg_pct": 180,
        "desc": "Thiên phẩm võ học do Tự Ngộ mà thành, một quyền phá tinh thần, luyện vô hạn tầng!",
    },
    # --- Phòng thủ ---
    "kim_chung_trao": {
        "code": "kim_chung_trao", "name": "Kim Chung Tráo", "mtype": "vo_hoc", "role": "phong_thu",
        "subtype": "Phòng Thủ · Vô Hạn Tầng", "quality": "ha", "source": "tan_tu", "sect": None,
        "learn_cost": 0, "difficulty": 1.05, "min_realm": 0,
        "atk_bonus": 2, "def_bonus": 14, "dmg_reduce_pct": 28, "reflect_pct": 10,
        "desc": "Võ học phòng thủ Tán Tu! Giảm 28% sát thương yêu thú đánh vào và phản 10% sát thương.",
    },
    "thai_cuc_hoa_kinh": {
        "code": "thai_cuc_hoa_kinh", "name": "Thái Cực Hóa Kình", "mtype": "vo_hoc", "role": "phong_thu",
        "subtype": "Phòng Thủ · Vô Hạn Tầng", "quality": "thuong", "source": "shop_or_drop", "sect": None,
        "learn_cost": 160, "difficulty": 1.35, "min_realm": 0,
        "atk_bonus": 10, "def_bonus": 28, "dmg_reduce_pct": 38, "reflect_pct": 22,
        "desc": "Lấy nhu khắc cương! Giảm 38% sát thương nhận vào và mượn lực phản lại 22% sát thương.",
    },
    # --- Thân pháp ---
    "lang_ba_vi_bo": {
        "code": "lang_ba_vi_bo", "name": "Lăng Ba Vi Bộ", "mtype": "vo_hoc", "role": "than_phap",
        "subtype": "Thân Pháp · Vô Hạn Tầng", "quality": "trung", "source": "shop_or_drop", "sect": None,
        "learn_cost": 130, "difficulty": 1.2, "min_realm": 0,
        "atk_bonus": 10, "def_bonus": 10, "dodge_pct": 26,
        "desc": "Thân pháp phiêu dật! Tăng +26% tỉ lệ Né Tránh hoàn toàn đòn đánh của yêu thú (tăng thêm theo Tầng Võ Ý!).",
    },
    "anh_bo_me_tung": {
        "code": "anh_bo_me_tung", "name": "Ảnh Bộ Mê Tung", "mtype": "vo_hoc", "role": "than_phap",
        "subtype": "Thân Pháp · Vô Hạn Tầng", "quality": "cuc", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.55, "min_realm": 1,
        "atk_bonus": 26, "def_bonus": 16, "dodge_pct": 36,
        "desc": "Thân pháp cực phẩm hóa tàn ảnh! +36% Né Tránh hoàn toàn đòn đánh và phản kích cực nhanh.",
    },
    # --- Bảo mệnh ---
    "quy_tuc_gia_tu": {
        "code": "quy_tuc_gia_tu", "name": "Quy Tức Bảo Mệnh Công", "mtype": "vo_hoc", "role": "bao_menh",
        "subtype": "Bảo Mệnh · Vô Hạn Tầng", "quality": "trung", "source": "shop_or_drop", "sect": None,
        "learn_cost": 150, "difficulty": 1.3, "min_realm": 0,
        "atk_bonus": 4, "def_bonus": 14, "revive_hp_pct": 32,
        "desc": "Võ học bảo mệnh! Khi sắp gục ngã trong Bí Cảnh, tự động bảo toàn tính mạng và hồi 32% HP (1 lần/trận).",
    },
    "bat_tu_huyet_don": {
        "code": "bat_tu_huyet_don", "name": "Bất Tử Huyết Độn Võ Ý", "mtype": "vo_hoc", "role": "bao_menh",
        "subtype": "Bảo Mệnh · Vô Hạn Tầng", "quality": "cuc", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.65, "min_realm": 1,
        "atk_bonus": 24, "def_bonus": 20, "revive_hp_pct": 48,
        "desc": "Tuyệt kỹ bảo mệnh cực phẩm! Chết hụt lập tức hồi 48% HP và kích phát sát thương phản kích.",
    },

    # ==================== 3. PHÁP THUẬT (10 BỘ — TỪ KIM ĐAN TRỞ LÊN · ĐỦ 4 TÁC DỤNG!) ====================
    # --- Đánh nhau ---
    "hoa_cau_thuat": {
        "code": "hoa_cau_thuat", "name": "Xích Diễm Hỏa Cầu Thuật", "mtype": "phap_thuat", "role": "tan_cong",
        "subtype": "Đánh Nhau (Kim Đan+)", "quality": "ha", "source": "shop_or_drop", "sect": None,
        "learn_cost": 260, "difficulty": 1.15, "min_realm": 2,
        "skill_dmg_pct": 165, "proc_rate": 44,
        "desc": "Pháp thuật tấn công cơ bản từ Kim Đan+, phóng hỏa cầu thiêu đốt yêu thú.",
    },
    "thanh_van_ngu_loi": {
        "code": "thanh_van_ngu_loi", "name": "Thanh Vân Ngự Lôi Chân Quyết", "mtype": "phap_thuat", "role": "tan_cong",
        "subtype": "Đánh Nhau (Kim Đan+)", "quality": "thuong", "source": "sect", "sect": "thanh_van",
        "learn_cost": 350, "difficulty": 1.4, "min_realm": 2,
        "skill_dmg_pct": 195, "proc_rate": 48,
        "desc": "Pháp thuật trấn sơn của Thanh Vân Môn, triệu hồi thiên lôi đánh yêu thú.",
    },
    "van_kiem_tru_ma_tran": {
        "code": "van_kiem_tru_ma_tran", "name": "Vạn Kiếm Tru Ma Kiếm Trận", "mtype": "phap_thuat", "role": "tan_cong",
        "subtype": "Đánh Nhau (Kim Đan+)", "quality": "cuc", "source": "sect", "sect": "van_kiem",
        "learn_cost": 520, "difficulty": 1.65, "min_realm": 2,
        "skill_dmg_pct": 225, "proc_rate": 50,
        "desc": "Kiếm trận cực phẩm của Vạn Kiếm Tông, vạn kiếm tề phát sát thương hủy diệt!",
    },
    "u_minh_huyet_sat": {
        "code": "u_minh_huyet_sat", "name": "U Minh Huyết Sát Thuật", "mtype": "phap_thuat", "role": "tan_cong",
        "subtype": "Đánh Nhau (Kim Đan+)", "quality": "cuc", "source": "sect", "sect": "huyen_am",
        "learn_cost": 520, "difficulty": 1.65, "min_realm": 2,
        "skill_dmg_pct": 235, "proc_rate": 48,
        "desc": "Ma pháp tàn độc của Huyền Âm Ma Giáo, gây sát thương cực lớn.",
    },
    "cuu_tieu_than_loi": {
        "code": "cuu_tieu_than_loi", "name": "Cửu Tiêu Thần Lôi Pháp", "mtype": "phap_thuat", "role": "tan_cong",
        "subtype": "Đánh Nhau (Nguyên Anh+)", "quality": "thien", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.1, "min_realm": 3,
        "skill_dmg_pct": 275, "proc_rate": 55,
        "desc": "Thiên phẩm pháp thuật đoạt từ Cổ Tiên Phế Tích hoặc Tự Ngộ, uy lực kinh thiên!",
    },
    # --- Phòng thủ ---
    "huyen_bang_ho_thuan": {
        "code": "huyen_bang_ho_thuan", "name": "Huyền Băng Hộ Thuẫn Thuật", "mtype": "phap_thuat", "role": "phong_thu",
        "subtype": "Phòng Thủ (Kim Đan+)", "quality": "trung", "source": "shop_or_drop", "sect": None,
        "learn_cost": 320, "difficulty": 1.3, "min_realm": 2,
        "dmg_reduce_pct": 42, "reflect_pct": 15,
        "desc": "Ngưng tụ khiên huyền băng vạn năm! Giảm 42% sát thương yêu thú và phản 15% băng sát.",
    },
    "ngu_hanh_ho_the_tran": {
        "code": "ngu_hanh_ho_the_tran", "name": "Ngũ Hành Đại Trận Hộ Thể", "mtype": "phap_thuat", "role": "phong_thu",
        "subtype": "Phòng Thủ (Kim Đan+)", "quality": "cuc", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.7, "min_realm": 2,
        "dmg_reduce_pct": 52, "reflect_pct": 28,
        "desc": "Pháp trận phòng thủ cực phẩm! Giảm 52% sát thương nhận vào và phản lại 28% sát thương.",
    },
    # --- Thân pháp ---
    "ngu_kiem_phi_hanh": {
        "code": "ngu_kiem_phi_hanh", "name": "Ngự Kiếm Phi Hành Thuật", "mtype": "phap_thuat", "role": "than_phap",
        "subtype": "Thân Pháp (Kim Đan+)", "quality": "thuong", "source": "shop_or_drop", "sect": None,
        "learn_cost": 380, "difficulty": 1.35, "min_realm": 2,
        "dodge_pct": 35, "skill_dmg_pct": 130,
        "desc": "Đạp phi kiếm lướt gió! +35% Né Tránh hoàn toàn đòn đánh yêu thú và tăng 30% sát thương phản kích.",
    },
    "hu_khong_na_di": {
        "code": "hu_khong_na_di", "name": "Hư Không Na Di Thuật", "mtype": "phap_thuat", "role": "than_phap",
        "subtype": "Thân Pháp (Nguyên Anh+)", "quality": "cuc", "source": "drop_or_comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 1.85, "min_realm": 3,
        "dodge_pct": 46, "skill_dmg_pct": 145,
        "desc": "Dịch chuyển tức thời trong hư không! +46% Né Tránh đòn đánh yêu thú.",
    },
    # --- Bảo mệnh ---
    "the_than_khoi_loi": {
        "code": "the_than_khoi_loi", "name": "Thế Thân Khôi Lỗi Thuật", "mtype": "phap_thuat", "role": "bao_menh",
        "subtype": "Bảo Mệnh (Kim Đan+)", "quality": "thuong", "source": "shop_or_drop", "sect": None,
        "learn_cost": 450, "difficulty": 1.45, "min_realm": 2,
        "revive_hp_pct": 45,
        "desc": "Pháp thuật bảo mệnh trứ danh! Khi trúng đòn chí tử, khôi lỗi tự thế mạng và hồi ngay 45% HP (1 lần/trận).",
    },

    # ==================== 4. THẦN THÔNG (9 BỘ — ĐỦ 4 TÁC DỤNG · ĐỐN NGỘ / TRUYỀN THỪA · CÓ HỒI CHIÊU!) ====================
    # --- Đánh nhau ---
    "phap_thien_tuong_dia": {
        "code": "phap_thien_tuong_dia", "name": "Pháp Thiên Tượng Địa", "mtype": "than_thong", "role": "tan_cong",
        "subtype": "Đánh Nhau · Thần Thông", "quality": "thien", "source": "inheritance", "sect": None,
        "learn_cost": 0, "difficulty": 2.2, "min_realm": 2,
        "skill_dmg_pct": 290, "cooldown": 4, "heal_pct": 20,
        "desc": "Đại Thần Thông! Hóa thân cự nhân giáng 290% sát thương & hồi 20% HP (Hồi chiêu: 4 trận).",
    },
    "chuong_thien_loi_phap": {
        "code": "chuong_thien_loi_phap", "name": "Chưởng Thiên Lôi Pháp", "mtype": "than_thong", "role": "tan_cong",
        "subtype": "Đánh Nhau · Thần Thông", "quality": "thien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.3, "min_realm": 2,
        "skill_dmg_pct": 320, "cooldown": 4, "heal_pct": 0,
        "desc": "Nắm giữ thiên kiếp giáng đòn 320% sát thương xuyên giáp (Hồi chiêu: 4 trận).",
    },
    "nhat_niem_vinh_hang": {
        "code": "nhat_niem_vinh_hang", "name": "Nhất Niệm Vĩnh Hằng", "mtype": "than_thong", "role": "tan_cong",
        "subtype": "Đánh Nhau · Tiên Thần Thông", "quality": "tien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.8, "min_realm": 3,
        "skill_dmg_pct": 420, "cooldown": 5, "heal_pct": 30,
        "desc": "Tiên phẩm Thần Thông cực hiếm! Một niệm định càn khôn, 420% sát thương & hồi 30% HP (Hồi chiêu: 5 trận).",
    },
    # --- Phòng thủ ---
    "bat_dong_minh_vuong": {
        "code": "bat_dong_minh_vuong", "name": "Bất Động Minh Vương Ấn", "mtype": "than_thong", "role": "phong_thu",
        "subtype": "Phòng Thủ · Thần Thông", "quality": "cuc", "source": "inheritance", "sect": None,
        "learn_cost": 0, "difficulty": 1.9, "min_realm": 1,
        "dmg_reduce_pct": 75, "reflect_pct": 45, "cooldown": 3,
        "desc": "Thần Thông phòng thủ tuyệt đối! Giảm 75% sát thương cả trận và phản lại 45% sát thương (Hồi chiêu: 3 trận).",
    },
    "hon_don_chung_ho_the": {
        "code": "hon_don_chung_ho_the", "name": "Hỗn Độn Chung Hộ Thể", "mtype": "than_thong", "role": "phong_thu",
        "subtype": "Phòng Thủ · Tiên Thần Thông", "quality": "tien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.7, "min_realm": 3,
        "dmg_reduce_pct": 88, "reflect_pct": 65, "cooldown": 4,
        "desc": "Triệu hồi hư ảnh Hỗn Độn Chung! Miễn nhiễm 88% sát thương & phản 65% sát thương (Hồi chiêu: 4 trận).",
    },
    # --- Thân pháp ---
    "suc_dia_thanh_thon": {
        "code": "suc_dia_thanh_thon", "name": "Súc Địa Thành Thốn", "mtype": "than_thong", "role": "than_phap",
        "subtype": "Thân Pháp · Thần Thông", "quality": "cuc", "source": "inheritance", "sect": None,
        "learn_cost": 0, "difficulty": 1.8, "min_realm": 1,
        "dodge_pct": 50, "skill_dmg_pct": 240, "cooldown": 3, "heal_pct": 15,
        "desc": "Truyền thừa Trưởng Bối! +50% Né Tránh cả trận, tung đòn 240% sát thương & hồi 15% HP (Hồi chiêu: 3 trận).",
    },
    "con_bang_cuc_toc": {
        "code": "con_bang_cuc_toc", "name": "Côn Bằng Cực Tốc", "mtype": "than_thong", "role": "than_phap",
        "subtype": "Thân Pháp · Thần Thông", "quality": "thien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.4, "min_realm": 2,
        "dodge_pct": 68, "skill_dmg_pct": 250, "cooldown": 4, "heal_pct": 0,
        "desc": "Tốc độ Côn Bằng thượng cổ! +68% Né Tránh đòn đánh yêu thú & tung 1 đòn 250% sát thương (Hồi chiêu: 4 trận).",
    },
    # --- Bảo mệnh ---
    "tich_huyet_trong_sinh": {
        "code": "tich_huyet_trong_sinh", "name": "Tích Huyết Trọng Sinh", "mtype": "than_thong", "role": "bao_menh",
        "subtype": "Bảo Mệnh · Thần Thông", "quality": "thien", "source": "inheritance", "sect": None,
        "learn_cost": 0, "difficulty": 2.3, "min_realm": 2,
        "revive_hp_pct": 70, "skill_dmg_pct": 220, "cooldown": 4,
        "desc": "Thần Thông bảo mệnh thượng thừa! Còn 1 giọt máu vẫn trọng sinh hồi 70% HP & phản công 220% (Hồi chiêu: 4 trận).",
    },
    "nghich_chuyen_thoi_khong": {
        "code": "nghich_chuyen_thoi_khong", "name": "Nghịch Chuyển Thời Không", "mtype": "than_thong", "role": "bao_menh",
        "subtype": "Bảo Mệnh · Tiên Thần Thông", "quality": "tien", "source": "comprehend", "sect": None,
        "learn_cost": 0, "difficulty": 2.9, "min_realm": 3,
        "revive_hp_pct": 100, "skill_dmg_pct": 300, "cooldown": 5,
        "desc": "Tiên Thần Thông bảo mệnh tối thượng! Khi sắp tử vong tự quay ngược thời gian hồi 100% HP & giáng 300% sát thương (Hồi chiêu: 5 trận).",
    },
}


def _get_cong_phap_slot(meta: dict) -> str:
    sub = meta.get("subtype", "")
    if "Song Tu" in sub:
        return "both"
    if "Luyện Thể" in sub:
        return "cong_phap_the"
    return "cong_phap_khi"


def load_martial_data(player: Player) -> dict:
    try:
        data = json.loads(player.martial_data or "{}")
        if not isinstance(data, dict):
            data = {}
    except Exception:
        data = {}
    data.setdefault("learned", {})
    active = data.setdefault("active", {})
    active.setdefault("cong_phap_khi", "")
    active.setdefault("cong_phap_the", "")
    active.setdefault("vo_hoc", "")
    active.setdefault("phap_thuat", "")
    active.setdefault("than_thong", "")

    old_cp = active.pop("cong_phap", "")
    if old_cp and old_cp in MARTIAL_CATALOG:
        slot = _get_cong_phap_slot(MARTIAL_CATALOG[old_cp])
        if slot == "cong_phap_the" and not active["cong_phap_the"]:
            active["cong_phap_the"] = old_cp
        elif not active["cong_phap_khi"]:
            active["cong_phap_khi"] = old_cp

    data.setdefault("than_thong_cd", 0)
    return data


def save_martial_data(player: Player, data: dict) -> None:
    player.martial_data = json.dumps(data, ensure_ascii=False)


def get_mastery_rank_label(proficiency: int, level: int = 1) -> str:
    if level > 1:
        return f"Võ Ý Tầng {level} ({proficiency}%)"
    if proficiency >= 100:
        return "Xuất Thần Nhập Hóa (100%)"
    if proficiency >= 80:
        return f"Viên Mãn ({proficiency}%)"
    if proficiency >= 55:
        return f"Đại Thành ({proficiency}%)"
    if proficiency >= 25:
        return f"Tiểu Thành ({proficiency}%)"
    return f"Sơ Nhập ({proficiency}%)"


def compute_martial_bonuses(player: Player) -> dict:
    data = load_martial_data(player)
    learned = data["learned"]
    active = data["active"]

    tu_vi_pct = 0
    atk_bonus = 0
    def_bonus = 0
    hp_bonus = 0

    active_cp_codes = []
    for slot in ("cong_phap_khi", "cong_phap_the"):
        c = active.get(slot, "")
        if c and c in MARTIAL_CATALOG and c in learned and c not in active_cp_codes:
            active_cp_codes.append(c)

    for cp_code in active_cp_codes:
        meta = MARTIAL_CATALOG[cp_code]
        entry = learned[cp_code]
        prof = int(entry.get("proficiency", 0))
        lvl = max(1, int(entry.get("level", 1)))
        mult = (1.0 + prof / 100.0) * (1.0 + (lvl - 1) * 0.25)
        tu_vi_pct += int(meta.get("tu_vi_pct", 0) * mult)
        atk_bonus += int(meta.get("atk_bonus", 0) * mult)
        def_bonus += int(meta.get("def_bonus", 0) * mult)
        hp_bonus += int(meta.get("hp_bonus", 0) * mult)

    if len(active_cp_codes) == 2:
        tu_vi_pct += 15
        atk_bonus = int(atk_bonus * 1.1) + 5
        def_bonus = int(def_bonus * 1.1) + 5

    vh_code = active.get("vo_hoc", "")
    if vh_code in MARTIAL_CATALOG and vh_code in learned:
        meta = MARTIAL_CATALOG[vh_code]
        entry = learned[vh_code]
        prof = int(entry.get("proficiency", 0))
        lvl = max(1, int(entry.get("level", 1)))
        mult = (1.0 + prof / 100.0) * (1.0 + (lvl - 1) * 0.45)
        atk_bonus += int(meta.get("atk_bonus", 0) * mult)
        def_bonus += int(meta.get("def_bonus", 0) * mult)

    return {
        "tu_vi_pct": tu_vi_pct,
        "atk_bonus": atk_bonus,
        "def_bonus": def_bonus,
        "hp_bonus": hp_bonus,
        "has_synergy": len(active_cp_codes) == 2,
    }


def get_martial_status(player: Player) -> dict:
    data = load_martial_data(player)
    learned = data["learned"]
    active = data["active"]

    skills_out = []
    for code, meta in MARTIAL_CATALOG.items():
        q_info = PILL_QUALITIES.get(meta["quality"], PILL_QUALITIES["ha"])
        is_learned = code in learned
        entry = learned.get(code, {"proficiency": 0, "level": 1})
        prof = int(entry.get("proficiency", 0))
        lvl = max(1, int(entry.get("level", 1)))
        is_active = (
            code in (active.get("cong_phap_khi"), active.get("cong_phap_the"))
            if meta["mtype"] == "cong_phap"
            else active.get(meta["mtype"]) == code
        )

        can_learn_direct = False
        source_label = ""
        if meta["source"] == "tan_tu":
            can_learn_direct = True
            source_label = "Tán Tu (Miễn phí)"
        elif meta["source"] == "sect":
            sect_name = SECTS.get(meta["sect"], {}).get("name", "")
            can_learn_direct = (player.sect_code == meta["sect"])
            source_label = f"Tông Môn: {sect_name}"
        elif meta["source"] == "shop_or_drop":
            can_learn_direct = True
            source_label = f"Trân Bảo Các ({meta['learn_cost']:,} LT) / Bí Cảnh"
        elif meta["source"] == "comprehend_or_sect":
            sect_name = SECTS.get(meta["sect"], {}).get("name", "")
            can_learn_direct = (player.sect_code == meta["sect"])
            source_label = f"Tự Ngộ / {sect_name}"
        elif meta["source"] == "drop_or_comprehend":
            source_label = "Đoạt tại Bí Cảnh / Tự Ngộ"
        elif meta["source"] == "inheritance":
            source_label = "Truyền Thừa Trưởng Bối / Đốn Ngộ"
        else:
            source_label = "Tự Ngộ (Cấp cao / Kỳ Ngộ)"

        req_realm_ok = player.realm_index >= meta["min_realm"]
        req_realm_name = REALMS[min(meta["min_realm"], len(REALMS) - 1)]["name"]
        role = meta.get("role", "tan_cong")

        skills_out.append(
            {
                "code": code,
                "name": meta["name"],
                "mtype": meta["mtype"],
                "mtype_label": MARTIAL_TYPES[meta["mtype"]],
                "role": role,
                "role_label": MARTIAL_ROLES.get(role, ""),
                "subtype": meta["subtype"],
                "quality_code": meta["quality"],
                "quality_name": q_info["name"],
                "quality_color": q_info["color"],
                "source_label": source_label,
                "learn_cost": meta["learn_cost"],
                "min_realm": meta["min_realm"],
                "min_realm_name": req_realm_name,
                "req_realm_ok": req_realm_ok,
                "is_learned": is_learned,
                "is_active": is_active,
                "can_learn_direct": can_learn_direct and req_realm_ok and not is_learned,
                "proficiency": prof,
                "level": lvl,
                "mastery_label": get_mastery_rank_label(prof, lvl) if is_learned else "Chưa học",
                "desc": meta["desc"],
            }
        )

    active_summary = {
        "cong_phap_khi": MARTIAL_CATALOG[active["cong_phap_khi"]]["name"] if active.get("cong_phap_khi") in MARTIAL_CATALOG else "Chưa kích hoạt",
        "cong_phap_the": MARTIAL_CATALOG[active["cong_phap_the"]]["name"] if active.get("cong_phap_the") in MARTIAL_CATALOG else "Chưa kích hoạt",
        "vo_hoc": MARTIAL_CATALOG[active["vo_hoc"]]["name"] if active.get("vo_hoc") in MARTIAL_CATALOG else "Chưa kích hoạt",
        "phap_thuat": MARTIAL_CATALOG[active["phap_thuat"]]["name"] if active.get("phap_thuat") in MARTIAL_CATALOG else "Chưa kích hoạt",
        "than_thong": MARTIAL_CATALOG[active["than_thong"]]["name"] if active.get("than_thong") in MARTIAL_CATALOG else "Chưa kích hoạt",
        "has_synergy": bool(active.get("cong_phap_khi") and active.get("cong_phap_the")),
    }

    return {
        "types": [{"key": k, "label": v} for k, v in MARTIAL_TYPES.items()],
        "roles": [{"key": k, "label": v} for k, v in MARTIAL_ROLES.items() if k != "tu_luyen"],
        "active_summary": active_summary,
        "than_thong_cd": int(data.get("than_thong_cd", 0)),
        "skills": skills_out,
    }


def learn_martial(db: Session, player: Player, code: str) -> dict:
    meta = MARTIAL_CATALOG.get(code)
    if not meta:
        return {"error": "Bí kíp không tồn tại."}

    data = load_martial_data(player)
    if code in data["learned"]:
        return {"error": f"Đạo hữu đã học [{meta['name']}] rồi!"}

    if player.realm_index < meta["min_realm"]:
        req_name = REALMS[meta["min_realm"]]["name"]
        return {"error": f"Cần đạt cảnh giới [{req_name}] trở lên mới có thể lĩnh hội [{meta['name']}]."}

    src = meta["source"]
    if src in ("comprehend", "inheritance", "drop_or_comprehend"):
        return {"error": f"[{meta['name']}] không thể mua trực tiếp — hãy Tự Ngộ, Thỉnh Giáo Trưởng Bối hoặc đoạt tại Bí Cảnh!"}
    if src in ("sect", "comprehend_or_sect") and player.sect_code != meta["sect"]:
        sect_name = SECTS.get(meta["sect"], {}).get("name", "")
        return {"error": f"Cần gia nhập [{sect_name}] mới được truyền thụ [{meta['name']}] (hoặc thử Tự Ngộ)."}

    cost = meta.get("learn_cost", 0)
    if player.linh_thach < cost:
        return {"error": f"Không đủ Linh Thạch (cần {cost:,}, hiện có {player.linh_thach:,})."}

    player.linh_thach -= cost
    data["learned"][code] = {"proficiency": 0, "level": 1}
    if meta["mtype"] == "cong_phap":
        slot = _get_cong_phap_slot(meta)
        if slot == "cong_phap_the" and not data["active"].get("cong_phap_the"):
            data["active"]["cong_phap_the"] = code
        elif slot == "cong_phap_khi" and not data["active"].get("cong_phap_khi"):
            data["active"]["cong_phap_khi"] = code
        elif slot == "both":
            if not data["active"].get("cong_phap_khi"):
                data["active"]["cong_phap_khi"] = code
            elif not data["active"].get("cong_phap_the"):
                data["active"]["cong_phap_the"] = code
    elif not data["active"].get(meta["mtype"]):
        data["active"][meta["mtype"]] = code

    save_martial_data(player, data)
    msg = f"📜 Lĩnh hội thành công {MARTIAL_TYPES[meta['mtype']]} [{meta['name']}]!"
    add_log(db, player, "tu_luyen", msg)
    db.commit()
    return {"success": True, "message": msg}


def activate_martial(db: Session, player: Player, code: str) -> dict:
    meta = MARTIAL_CATALOG.get(code)
    if not meta:
        return {"error": "Kỹ năng không tồn tại."}

    data = load_martial_data(player)
    if code not in data["learned"]:
        return {"error": f"Bạn chưa học [{meta['name']}]."}

    if player.realm_index < meta["min_realm"]:
        req_name = REALMS[meta["min_realm"]]["name"]
        return {"error": f"Cần đạt cảnh giới [{req_name}] trở lên mới có thể thi triển [{meta['name']}]."}

    mtype = meta["mtype"]
    if mtype == "cong_phap":
        if data["active"].get("cong_phap_khi") == code:
            data["active"]["cong_phap_khi"] = ""
            msg = f"Đã tạm ngưng vận hành [{meta['name']}]."
        elif data["active"].get("cong_phap_the") == code:
            data["active"]["cong_phap_the"] = ""
            msg = f"Đã tạm ngưng vận hành [{meta['name']}]."
        else:
            slot = _get_cong_phap_slot(meta)
            if slot == "cong_phap_the":
                data["active"]["cong_phap_the"] = code
                slot_name = "Mạch Luyện Thể"
            elif slot == "cong_phap_khi":
                data["active"]["cong_phap_khi"] = code
                slot_name = "Mạch Luyện Khí"
            else:
                if not data["active"].get("cong_phap_khi"):
                    data["active"]["cong_phap_khi"] = code
                    slot_name = "Mạch Luyện Khí"
                elif not data["active"].get("cong_phap_the"):
                    data["active"]["cong_phap_the"] = code
                    slot_name = "Mạch Luyện Thể"
                else:
                    data["active"]["cong_phap_khi"] = code
                    slot_name = "Mạch Luyện Khí"
            synergy = " ✨ Kích hoạt Cộng Hưởng Thể-Khí Song Tu (+15% Tu Luyện, +10% Công/Thủ)!" if (data["active"].get("cong_phap_khi") and data["active"].get("cong_phap_the")) else ""
            msg = f"⚡ Đã kích hoạt [{meta['name']}] vào {slot_name}!{synergy}"
    else:
        if data["active"].get(mtype) == code:
            data["active"][mtype] = ""
            msg = f"Đã tạm ngưng vận hành [{meta['name']}]."
        else:
            data["active"][mtype] = code
            msg = f"⚡ Đã kích hoạt {MARTIAL_TYPES[mtype]}: [{meta['name']}]!"

    save_martial_data(player, data)
    add_log(db, player, "tu_luyen", msg)
    db.commit()
    return {"success": True, "message": msg}


def practice_martial(db: Session, player: Player, code: str) -> dict:
    meta = MARTIAL_CATALOG.get(code)
    if not meta:
        return {"error": "Kỹ năng không tồn tại."}

    data = load_martial_data(player)
    if code not in data["learned"]:
        return {"error": f"Bạn chưa học [{meta['name']}]."}

    if player.stamina < 12:
        return {"error": f"Không đủ Thể Lực (cần 12, hiện có {player.stamina}). Hãy Điều Tức trước."}

    player.stamina -= 12
    entry = data["learned"][code]
    prof = int(entry.get("proficiency", 0))
    lvl = max(1, int(entry.get("level", 1)))

    diff = meta.get("difficulty", 1.0)
    crit = 2 if random.random() < 0.18 else 1
    gain = max(4, int((16 / diff) * random.uniform(0.85, 1.2) * crit))
    new_prof = prof + gain

    extra_msg = ""
    if meta["mtype"] == "vo_hoc" and new_prof >= 100:
        lvl += 1
        new_prof = new_prof - 100
        atk_up = max(3, int(3 * (1.2 ** min(lvl, 12))))
        player.atk += atk_up
        extra_msg = f" 🔥 Đột phá Võ Ý lên [Tầng {lvl}] (Không giới hạn)! Vĩnh viễn +{atk_up:,} Công Kích!"
    else:
        new_prof = min(100, new_prof)
        if meta["mtype"] == "cong_phap" and "Thể" in meta["subtype"]:
            hp_up = max(8, (player.realm_index + 1) * 8)
            def_up = max(1, (player.realm_index + 1) * 2)
            player.max_hp += hp_up
            player.defense += def_up
            extra_msg = f" Nhục thân tôi luyện: +{hp_up:,} HP, +{def_up:,} Thủ!"

    entry["proficiency"] = new_prof
    entry["level"] = lvl
    data["learned"][code] = entry
    save_martial_data(player, data)

    crit_txt = " (Đốn Ngộ x2!)" if crit == 2 else ""
    msg = f"🥋 Diễn luyện [{meta['name']}]{crit_txt}: Thuần thục +{gain}% → {get_mastery_rank_label(new_prof, lvl)}.{extra_msg}"
    add_log(db, player, "tu_luyen", msg)
    db.commit()
    return {"success": True, "message": msg}


def comprehend_martial(db: Session, player: Player, mode: str = "tu_ngo") -> dict:
    if player.stamina < 25:
        return {"error": f"Cần 25 Thể Lực để tĩnh tâm ngộ đạo (hiện có {player.stamina})."}
    if player.linh_thach < 50:
        return {"error": f"Cần 50 Linh Thạch bày tụ linh trận (hiện có {player.linh_thach:,})."}

    if mode == "truong_boi" and player.sect_code == "tan_tu":
        return {"error": "Bạn đang là Tán Tu, hãy gia nhập 1 Tông Môn trước khi Thỉnh Giáo Trưởng Bối!"}

    player.stamina -= 25
    player.linh_thach -= 50

    data = load_martial_data(player)
    learned = data["learned"]

    apt_bonus = {"ha": 0, "trung": 4, "thuong": 8, "cuc": 12, "thien": 18, "tien": 25}.get(player.aptitude_code or "ha", 0)
    tt_bonus = min(20, (player.than_thuc or 10) // 6)
    chance = min(78, 25 + player.realm_index * 5 + apt_bonus + tt_bonus)

    if mode == "truong_boi":
        pool = [
            c for c, m in MARTIAL_CATALOG.items()
            if c not in learned
            and player.realm_index >= m["min_realm"]
            and (m["source"] in ("inheritance", "sect", "comprehend_or_sect") and (m["sect"] in (None, player.sect_code)))
        ]
    else:
        pool = [
            c for c, m in MARTIAL_CATALOG.items()
            if c not in learned
            and player.realm_index >= m["min_realm"]
            and m["source"] in ("comprehend", "comprehend_or_sect", "drop_or_comprehend", "inheritance")
        ]

    if pool and random.randint(1, 100) <= chance:
        chosen_code = random.choice(pool)
        meta = MARTIAL_CATALOG[chosen_code]
        data["learned"][chosen_code] = {"proficiency": 10, "level": 1}
        if meta["mtype"] == "cong_phap":
            slot = _get_cong_phap_slot(meta)
            if slot == "cong_phap_the" and not data["active"].get("cong_phap_the"):
                data["active"]["cong_phap_the"] = chosen_code
            elif not data["active"].get("cong_phap_khi"):
                data["active"]["cong_phap_khi"] = chosen_code
        elif not data["active"].get(meta["mtype"]):
            data["active"][meta["mtype"]] = chosen_code
        save_martial_data(player, data)

        prefix = "🙏 Trưởng Bối Tông Môn cảm thấy bạn tư chất phi phàm, ban truyền thừa" if mode == "truong_boi" else "🌌 Linh quang chợt lóe! Đạo hữu Đốn Ngộ lĩnh hội"
        msg = f"{prefix} {MARTIAL_TYPES[meta['mtype']]} [{meta['name']}] ({PILL_QUALITIES[meta['quality']]['name']})!"
        add_log(db, player, "dot_pha", msg)
        db.commit()
        return {"success": True, "discovered": meta["name"], "message": msg}

    tv_gain = max(30, (player.realm_index + 1) * 45)
    player.tu_vi = min(player.max_tu_vi, player.tu_vi + tv_gain)
    msg = (
        f"🧘 {'Thỉnh giáo Trưởng Bối' if mode == 'truong_boi' else 'Tĩnh tọa Tự Ngộ'} chưa ngộ ra tuyệt học mới "
        f"(tỉ lệ {chance}%), nhưng tâm cảnh sáng rõ nhận +{tv_gain:,} Tu Vi."
    )
    add_log(db, player, "tu_luyen", msg)
    db.commit()
    return {"success": False, "message": msg}
