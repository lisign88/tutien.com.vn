"""Nhánh con trong Động Phủ: Luyện Khí (Rèn Pháp Bảo & Tự Rèn Lò Luyện Đan)."""

import random
from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_item_to_inventory, add_log
from backend.core.world_data import ITEMS, REALMS

FORGE_RECIPES = [
    # --- Tự rèn Lò Luyện Đan ---
    {
        "code": "lo_dat_nung", "name": "Thổ Nê Đan Lô", "category": "Lò Luyện Đan",
        "rarity": "Phàm Phẩm", "cost_linh_thach": 26, "cost_stamina": 12, "min_realm": 0, "base_rate": 85,
        "desc": "Tự rèn Lò Luyện Đan cơ bản (+6% thành đan). Rẻ hơn mua ở Vạn Bảo Các!",
    },
    {
        "code": "lo_thanh_dong", "name": "Thanh Đồng Đan Lô", "category": "Lò Luyện Đan",
        "rarity": "Linh Phẩm", "cost_linh_thach": 145, "cost_stamina": 18, "min_realm": 0, "base_rate": 75,
        "desc": "Tự rèn Đan Lô thanh đồng (+14% thành đan, +12% phẩm chất cao, +10% kháng Đan Lôi).",
    },
    {
        "code": "lo_huyen_hoa", "name": "Huyền Hỏa Đan Đỉnh", "category": "Lò Luyện Đan",
        "rarity": "Bảo Phẩm", "cost_linh_thach": 780, "cost_stamina": 25, "min_realm": 1, "base_rate": 65,
        "desc": "Tự rèn Bảo Đỉnh (+22% thành đan, +25% phẩm chất cao, +22% kháng Đan Lôi).",
    },
    {
        "code": "lo_bat_quai", "name": "Bát Quái Tử Kim Lô", "category": "Lò Luyện Đan",
        "rarity": "Tiên Phẩm", "cost_linh_thach": 4200, "cost_stamina": 32, "min_realm": 2, "base_rate": 54,
        "desc": "Tự rèn Tiên Lô (+30% thành đan, +40% phẩm chất cao, +38% kháng Đan Lôi).",
    },
    {
        "code": "lo_hon_don", "name": "Hỗn Độn Càn Khôn Đỉnh", "category": "Lò Luyện Đan",
        "rarity": "Thần Phẩm", "cost_linh_thach": 21000, "cost_stamina": 40, "min_realm": 4, "base_rate": 45,
        "desc": "Tự rèn Thần Đỉnh (+40% thành đan, +60% phẩm chất cao, +58% kháng Đan Lôi).",
    },
    # --- Tự rèn Pháp Bảo ---
    {
        "code": "thanh_phong_kiem", "name": "Thanh Phong Kiếm", "category": "Pháp Bảo",
        "rarity": "Phàm Phẩm", "cost_linh_thach": 52, "cost_stamina": 15, "min_realm": 0, "base_rate": 82,
        "desc": "Rèn Thanh Phong Kiếm (+20 Công Kích).",
    },
    {
        "code": "huyen_thiet_giap", "name": "Huyền Thiết Hộ Giáp", "category": "Pháp Bảo",
        "rarity": "Linh Phẩm", "cost_linh_thach": 115, "cost_stamina": 18, "min_realm": 0, "base_rate": 74,
        "desc": "Rèn Huyền Thiết Hộ Giáp (+18 Thủ, +120 HP).",
    },
    {
        "code": "tu_quang_kiem", "name": "Tử Quang Phi Kiếm", "category": "Pháp Bảo",
        "rarity": "Bảo Phẩm", "cost_linh_thach": 460, "cost_stamina": 25, "min_realm": 1, "base_rate": 64,
        "desc": "Rèn Tử Quang Phi Kiếm (+95 Công, +25 Thủ, +180 HP). Yêu cầu: Trúc Cơ+.",
    },
    {
        "code": "tru_tien_kiem", "name": "Tru Tiên Cổ Kiếm", "category": "Pháp Bảo",
        "rarity": "Tiên Phẩm", "cost_linh_thach": 2800, "cost_stamina": 35, "min_realm": 2, "base_rate": 50,
        "desc": "Rèn thần binh Tru Tiên Cổ Kiếm (+450 Công, +150 Thủ, +1.000 HP). Yêu cầu: Kim Đan+.",
    },
]


def list_forge_recipes(player: Player) -> list[dict]:
    has_metal_or_fire = any(e in (player.elements or "") for e in ("Kim", "Hỏa", "Lôi", "Vô"))
    elem_bonus = 10 if has_metal_or_fire else 0

    result = []
    for r in FORGE_RECIPES:
        req = REALMS[min(r["min_realm"], len(REALMS) - 1)]
        rate = min(98, r["base_rate"] + elem_bonus + min(12, player.realm_index * 2))
        result.append(
            {
                **r,
                "min_realm_name": f"Cấp {req['level']} · {req['name']}",
                "success_rate": rate,
                "unlocked": player.realm_index >= r["min_realm"],
            }
        )
    return result


def forge_artifact(db: Session, player: Player, recipe_code: str) -> dict:
    recipe = next((r for r in FORGE_RECIPES if r["code"] == recipe_code), None)
    if not recipe or recipe_code not in ITEMS:
        return {"error": "Bản vẽ không tồn tại."}

    if player.realm_index < recipe["min_realm"]:
        req_name = REALMS[recipe["min_realm"]]["name"]
        return {"error": f"Cần đạt cảnh giới {req_name} trở lên mới đủ chân hỏa rèn [{recipe['name']}]."}

    if player.linh_thach < recipe["cost_linh_thach"]:
        return {"error": f"Không đủ Linh Thạch (cần {recipe['cost_linh_thach']:,}, hiện có {player.linh_thach:,})."}

    if player.stamina < recipe["cost_stamina"]:
        return {"error": f"Không đủ Thể Lực (cần {recipe['cost_stamina']}, hiện có {player.stamina}). Hãy Điều Tức trước."}

    player.linh_thach -= recipe["cost_linh_thach"]
    player.stamina -= recipe["cost_stamina"]

    has_metal_or_fire = any(e in (player.elements or "") for e in ("Kim", "Hỏa", "Lôi", "Vô"))
    elem_bonus = 10 if has_metal_or_fire else 0
    final_rate = min(98, recipe["base_rate"] + elem_bonus + min(12, player.realm_index * 2))

    if random.randint(1, 100) <= final_rate:
        add_item_to_inventory(db, player, recipe_code, 1)
        bonus_note = ""
        if random.random() < 0.20:
            extra_atk = max(3, (player.realm_index + 1) * 4)
            player.atk += extra_atk
            bonus_note = f" Khí linh cộng hưởng giúp đạo hữu tăng thêm +{extra_atk:,} Công Kích vĩnh viễn!"

        msg = f"⚒️ Rèn thành công [{recipe['name']}] (đã đưa vào Túi Càn Khôn)!{bonus_note}"
        add_log(db, player, "vat_pham", msg)
        db.commit()
        db.refresh(player)
        return {"success": True, "message": msg}

    refund = int(recipe["cost_linh_thach"] * 0.3)
    player.linh_thach += refund
    msg = f"💥 Phôi quặng rạn nứt! Rèn [{recipe['name']}] thất bại (tỉ lệ {final_rate}%), thu hồi được {refund:,} Linh Thạch."
    add_log(db, player, "vat_pham", msg)
    db.commit()
    db.refresh(player)
    return {"success": False, "message": msg}
