"""Nhánh con trong Động Phủ: Luyện Đan (Đan Phòng)."""

import random
from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_item_to_inventory, add_log
from backend.core.world_data import ITEMS, REALMS

DAN_RECIPES = [
    {
        "code": "tu_khi_dan",
        "name": "Tụ Khí Đan",
        "rarity": "Phàm Phẩm",
        "cost_linh_thach": 18,
        "cost_stamina": 10,
        "min_realm": 0,
        "base_rate": 85,
        "desc": "Luyện chế Tụ Khí Đan (+100 Tu Vi). Rẻ hơn mua ở Vạn Bảo Các!",
    },
    {
        "code": "hoi_xuan_dan",
        "name": "Hồi Xuân Đan",
        "rarity": "Phàm Phẩm",
        "cost_linh_thach": 15,
        "cost_stamina": 10,
        "min_realm": 0,
        "base_rate": 88,
        "desc": "Luyện chế Hồi Xuân Đan (Hồi đầy HP + 50 Thể Lực).",
    },
    {
        "code": "truc_co_dan",
        "name": "Trúc Cơ Đan",
        "rarity": "Linh Phẩm",
        "cost_linh_thach": 85,
        "cost_stamina": 16,
        "min_realm": 0,
        "base_rate": 72,
        "desc": "Luyện chế Trúc Cơ Đan (+400 Tu Vi, +15% tỉ lệ Đột Phá).",
    },
    {
        "code": "kim_nguyen_dan",
        "name": "Kim Nguyên Đan",
        "rarity": "Bảo Phẩm",
        "cost_linh_thach": 320,
        "cost_stamina": 22,
        "min_realm": 1,
        "base_rate": 62,
        "desc": "Luyện chế Kim Nguyên Đan (+2.000 Tu Vi, +20% Đột Phá). Yêu cầu: Trúc Cơ+.",
    },
    {
        "code": "do_kiep_dan",
        "name": "Độ Kiếp Thần Đan",
        "rarity": "Tiên Phẩm",
        "cost_linh_thach": 1350,
        "cost_stamina": 30,
        "min_realm": 2,
        "base_rate": 52,
        "desc": "Luyện chế Độ Kiếp Thần Đan (+15.000 Tu Vi, +35% Đột Phá). Yêu cầu: Kim Đan+.",
    },
]


def list_dan_recipes(player: Player) -> list[dict]:
    has_fire_or_wood = any(e in (player.elements or "") for e in ("Hỏa", "Mộc", "Vô"))
    elem_bonus = 10 if has_fire_or_wood else 0
    sect_bonus = 10 if player.sect_code == "dan_dinh" else 0

    result = []
    for r in DAN_RECIPES:
        req = REALMS[min(r["min_realm"], len(REALMS) - 1)]
        rate = min(98, r["base_rate"] + elem_bonus + sect_bonus + min(12, player.realm_index * 2))
        result.append(
            {
                **r,
                "min_realm_name": f"Cấp {req['level']} · {req['name']}",
                "success_rate": rate,
                "unlocked": player.realm_index >= r["min_realm"],
            }
        )
    return result


def craft_dan(db: Session, player: Player, recipe_code: str) -> dict:
    recipe = next((r for r in DAN_RECIPES if r["code"] == recipe_code), None)
    if not recipe or recipe_code not in ITEMS:
        return {"error": "Đan phương không tồn tại."}

    if player.realm_index < recipe["min_realm"]:
        req_name = REALMS[recipe["min_realm"]]["name"]
        return {"error": f"Cần đạt cảnh giới {req_name} trở lên mới đủ hỏa hầu luyện chế {recipe['name']}."}

    if player.linh_thach < recipe["cost_linh_thach"]:
        return {"error": f"Không đủ Linh Thạch (cần {recipe['cost_linh_thach']:,}, hiện có {player.linh_thach:,})."}

    if player.stamina < recipe["cost_stamina"]:
        return {"error": f"Không đủ Thể Lực (cần {recipe['cost_stamina']}, hiện có {player.stamina}). Hãy Điều Tức trước."}

    player.linh_thach -= recipe["cost_linh_thach"]
    player.stamina -= recipe["cost_stamina"]

    # Nguyên tố Hỏa / Mộc / Vô và tông môn Đan Đỉnh Cốc tăng tỉ lệ thành công
    has_fire_or_wood = any(e in (player.elements or "") for e in ("Hỏa", "Mộc", "Vô"))
    elem_bonus = 10 if has_fire_or_wood else 0
    sect_bonus = 10 if player.sect_code == "dan_dinh" else 0
    final_rate = min(98, recipe["base_rate"] + elem_bonus + sect_bonus + min(12, player.realm_index * 2))

    if random.randint(1, 100) <= final_rate:
        # 20% xuất Đan Cực Phẩm (ra 2 viên!)
        qty = 2 if random.random() < 0.20 else 1
        add_item_to_inventory(db, player, recipe_code, qty)
        if qty == 2:
            msg = f"🔥 Đan hương ngào ngạt! Luyện thành công Cực Phẩm [{recipe['name']}] x2 viên (đã đưa vào Túi Càn Khôn)!"
        else:
            msg = f"🔥 Luyện đan thành công! Thu được [{recipe['name']}] x1 (đã đưa vào Túi Càn Khôn)."
        add_log(db, player, "vat_pham", msg)
        db.commit()
        db.refresh(player)
        return {"success": True, "quantity": qty, "message": msg}

    msg = f"💨 Hỏa hầu bất ổn, lò đan nổ nhẹ — luyện [{recipe['name']}] thất bại (tỉ lệ {final_rate}%)."
    add_log(db, player, "vat_pham", msg)
    db.commit()
    db.refresh(player)
    return {"success": False, "quantity": 0, "message": msg}
