"""Nhánh con trong Động Phủ: Luyện Võ (Diễn Võ Trường — Rèn Thể & Võ Kỹ)."""

import random
from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_log, compute_effective_stats

MARTIAL_DRILLS = [
    {
        "code": "luyen_kiem_quyen",
        "name": "Luyện Kiếm & Quyền Pháp",
        "cost_stamina": 15,
        "cost_linh_thach": 10,
        "focus": "Công Kích (+ATK)",
        "desc": "Diễn luyện kiếm ý và quyền kình trong Động Phủ, tăng vĩnh viễn Công Kích.",
    },
    {
        "code": "kim_cuong_the",
        "name": "Kim Cương Luyện Thể",
        "cost_stamina": 15,
        "cost_linh_thach": 10,
        "focus": "Phòng Thủ (+DEF) & Sinh Lực (+HP)",
        "desc": "Tôi luyện gân cốt da thịt cứng như huyền thiết, tăng vĩnh viễn Phòng Thủ và Sinh Lực.",
    },
    {
        "code": "thong_mach_vo_dao",
        "name": "Thông Mạch Võ Đạo",
        "cost_stamina": 20,
        "cost_linh_thach": 18,
        "focus": "Toàn diện (ATK + DEF + HP)",
        "desc": "Vận chuyển chân khí khắp kinh mạch, rèn luyện toàn diện cả Công, Thủ lẫn Sinh Lực.",
    },
]


def list_martial_drills() -> list[dict]:
    return MARTIAL_DRILLS


def train_martial(db: Session, player: Player, drill_code: str) -> dict:
    drill = next((d for d in MARTIAL_DRILLS if d["code"] == drill_code), None)
    if not drill:
        return {"error": "Bài luyện võ không tồn tại."}

    if player.stamina < drill["cost_stamina"]:
        return {"error": f"Thể lực không đủ (cần {drill['cost_stamina']}, hiện có {player.stamina}). Hãy Điều Tức trước."}

    if player.linh_thach < drill["cost_linh_thach"]:
        return {"error": f"Cần {drill['cost_linh_thach']:,} Linh Thạch để mua dược liệu phụ trợ (hiện có {player.linh_thach:,})."}

    player.stamina -= drill["cost_stamina"]
    player.linh_thach -= drill["cost_linh_thach"]

    # Sức mạnh tăng theo cảnh giới hiện tại
    tier = max(1, player.realm_index + 1)
    scale = int(1.28 ** min(player.realm_index, 18))
    crit = 2 if random.random() < 0.18 else 1
    crit_txt = " (Đốn Ngộ Võ Ý x2!)" if crit == 2 else ""

    atk_gain = 0
    def_gain = 0
    hp_gain = 0

    if drill_code == "luyen_kiem_quyen":
        atk_gain = max(2, int((2 + tier) * scale * random.uniform(0.9, 1.25))) * crit
        player.atk += atk_gain
        detail = f"+{atk_gain:,} Công Kích"
    elif drill_code == "kim_cuong_the":
        def_gain = max(1, int((1 + tier * 0.7) * scale * random.uniform(0.9, 1.25))) * crit
        hp_gain = max(12, int((12 + tier * 6) * scale * random.uniform(0.9, 1.25))) * crit
        player.defense += def_gain
        player.max_hp += hp_gain
        detail = f"+{def_gain:,} Phòng Thủ, +{hp_gain:,} Sinh Lực tối đa"
    else:
        atk_gain = max(1, int((1 + tier * 0.65) * scale)) * crit
        def_gain = max(1, int((1 + tier * 0.5) * scale)) * crit
        hp_gain = max(10, int((10 + tier * 4) * scale)) * crit
        player.atk += atk_gain
        player.defense += def_gain
        player.max_hp += hp_gain
        detail = f"+{atk_gain:,} Công, +{def_gain:,} Thủ, +{hp_gain:,} HP tối đa"

    eff = compute_effective_stats(player)
    player.hp = min(eff["effective_max_hp"], player.hp + hp_gain)

    msg = f"🥋 Hoàn thành [{drill['name']}]{crit_txt}: vĩnh viễn nhận {detail}!"
    add_log(db, player, "tu_luyen", msg)
    db.commit()
    db.refresh(player)
    return {
        "success": True,
        "crit": crit == 2,
        "atk_gain": atk_gain,
        "def_gain": def_gain,
        "hp_gain": hp_gain,
        "message": msg,
    }
