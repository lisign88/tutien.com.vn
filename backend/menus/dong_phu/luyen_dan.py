"""Nhánh con trong Động Phủ: Luyện Đan (7 Cấp x 9 Tinh, 6 Phẩm Chất, Tạp Chất, Đan Lôi Kiếp, Nguyên Liệu, Lò Luyện)."""

import json
import random
from sqlalchemy.orm import Session

from backend.core.models import InventoryItem, Player
from backend.core.player_service import add_item_to_inventory, add_log
from backend.core.world_data import (
    ALCHEMY_RANKS,
    ITEMS,
    PILL_QUALITIES,
    PILL_QUALITY_ORDER,
    get_alchemy_title,
)

# 14 Đan Phương chuyên biệt cho từng bậc Luyện Đan & Cảnh Giới
DAN_RECIPES = [
    # Bậc 0: Phụ Trợ (Luyện Thể)
    {
        "code": "luyen_the_tan", "tier": 0, "realm_label": "Luyện Thể", "cost_stamina": 8,
        "base_rate": 38, "materials": {"linh_thao": 2},
    },
    {
        "code": "hoi_xuan_dan", "tier": 0, "realm_label": "Luyện Thể", "cost_stamina": 8,
        "base_rate": 40, "materials": {"linh_thao": 1, "huyet_sam": 1},
    },
    # Bậc 1: Học Đồ (Trúc Cơ)
    {
        "code": "tu_khi_dan", "tier": 1, "realm_label": "Luyện Thể / Trúc Cơ", "cost_stamina": 12,
        "base_rate": 32, "materials": {"tu_linh_hoa": 2, "huyet_sam": 1},
    },
    {
        "code": "truc_co_dan", "tier": 1, "realm_label": "Trúc Cơ", "cost_stamina": 14,
        "base_rate": 28, "materials": {"tu_linh_hoa": 2, "ngoc_tuy_chi": 2},
    },
    # Bậc 2: Đại Sư (Kim Đan) — bắt đầu có Đan Lôi Kiếp nếu ra phẩm chất Cực/Thiên/Tiên!
    {
        "code": "kim_nguyen_dan", "tier": 2, "realm_label": "Kim Đan", "cost_stamina": 18,
        "base_rate": 26, "materials": {"hoa_duong_qua": 2, "kim_linh_can": 2},
    },
    {
        "code": "huyet_khi_dan", "tier": 2, "realm_label": "Kim Đan", "cost_stamina": 18,
        "base_rate": 25, "materials": {"hoa_duong_qua": 2, "huyet_sam": 3},
    },
    # Bậc 3: Tông Sư (Nguyên Anh / Hóa Thần)
    {
        "code": "nguyen_anh_dan", "tier": 3, "realm_label": "Nguyên Anh", "cost_stamina": 22,
        "base_rate": 24, "materials": {"u_minh_lien": 2, "thien_tinh_thao": 2},
    },
    {
        "code": "hoa_than_linh_dan", "tier": 3, "realm_label": "Hóa Thần", "cost_stamina": 24,
        "base_rate": 22, "materials": {"u_minh_lien": 3, "thien_tinh_thao": 2},
    },
    # Bậc 4: Đan Vương (Luyện Hư / Hợp Thể)
    {
        "code": "luyen_hu_dan", "tier": 4, "realm_label": "Luyện Hư", "cost_stamina": 26,
        "base_rate": 20, "materials": {"long_huyet_hoa": 2, "thai_at_moc": 2},
    },
    {
        "code": "hop_the_than_dan", "tier": 4, "realm_label": "Hợp Thể", "cost_stamina": 28,
        "base_rate": 18, "materials": {"long_huyet_hoa": 3, "thai_at_moc": 2},
    },
    # Bậc 5: Đan Thánh (Đại Thừa / Độ Kiếp)
    {
        "code": "dai_thua_tien_dan", "tier": 5, "realm_label": "Đại Thừa", "cost_stamina": 32,
        "base_rate": 18, "materials": {"phuong_hoang_chi": 2, "loi_van_qua": 2},
    },
    {
        "code": "do_kiep_dan", "tier": 5, "realm_label": "Độ Kiếp", "cost_stamina": 35,
        "base_rate": 16, "materials": {"phuong_hoang_chi": 3, "loi_van_qua": 3},
    },
    # Bậc 6: Đan Đế (Tiên Giới)
    {
        "code": "cuu_chuyen_tien_dan", "tier": 6, "realm_label": "Tiên Giới", "cost_stamina": 40,
        "base_rate": 15, "materials": {"hon_don_lien": 2, "tien_tuy_tinh": 2},
    },
    {
        "code": "hon_don_dao_dan", "tier": 6, "realm_label": "Đỉnh Cao Tiên Giới", "cost_stamina": 45,
        "base_rate": 12, "materials": {"hon_don_lien": 3, "tien_tuy_tinh": 3},
    },
]


def _load_mastery(player: Player) -> dict:
    try:
        data = json.loads(player.alchemy_mastery or "{}")
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_mastery(player: Player, mastery: dict) -> None:
    player.alchemy_mastery = json.dumps(mastery, ensure_ascii=False)


def _get_equipped_furnace(player: Player) -> dict | None:
    for inv in player.inventory:
        if inv.item_type == "lo_luyen" and inv.is_equipped and inv.item_code in ITEMS:
            return ITEMS[inv.item_code]
    return None


def _get_inventory_counts(player: Player) -> dict[str, int]:
    counts: dict[str, int] = {}
    for inv in player.inventory:
        counts[inv.item_code] = counts.get(inv.item_code, 0) + inv.quantity
    return counts


def _calc_success_rate(player: Player, recipe: dict, mastery_entry: dict, furnace: dict | None) -> int:
    proficiency = int(mastery_entry.get("proficiency", 0))
    furnace_bonus = furnace.get("rate_bonus", 0) if furnace else 0
    has_elem = any(e in (player.elements or "") for e in ("Hỏa", "Mộc", "Vô"))
    elem_bonus = 8 if has_elem else 0
    sect_bonus = 10 if player.sect_code == "dan_dinh" else 0
    rank = player.alchemy_rank or 0
    star = max(1, player.alchemy_star or 1)

    # Nếu luyện đan vượt 1 bậc sẽ khó hơn; luyện đan bậc thấp hơn được cộng thêm độ thuần thục nghề
    tier_diff = recipe["tier"] - rank
    rank_mod = (star - 1) * 2 - (tier_diff * 14 if tier_diff > 0 else tier_diff * 12)

    rate = recipe["base_rate"] + int(proficiency * 0.48) + furnace_bonus + elem_bonus + sect_bonus + rank_mod
    return max(8, min(98, rate))


def _get_tier_progress(player: Player, mastery: dict, furnace: dict | None) -> dict:
    rank = player.alchemy_rank or 0
    cur_recipes = [r for r in DAN_RECIPES if r["tier"] == rank]
    next_recipes = [r for r in DAN_RECIPES if r["tier"] == rank + 1]

    best_cur_prof = 0
    best_cur_rate = 0
    for r in cur_recipes:
        m = mastery.get(r["code"], {})
        best_cur_prof = max(best_cur_prof, int(m.get("proficiency", 0)))
        best_cur_rate = max(best_cur_rate, _calc_success_rate(player, r, m, furnace))

    next_tier_successes = sum(int(mastery.get(r["code"], {}).get("success_count", 0)) for r in next_recipes)

    # Mở khóa thử luyện đan bậc trên khi đan bậc hiện tại thuần thục >= 80% và tỉ lệ thành đan > 80%
    can_try_next_tier = (best_cur_prof >= 80 and best_cur_rate > 80) if rank < len(ALCHEMY_RANKS) - 1 else False
    # Điều kiện chính thức lên Đại Cấp: thuần thục bậc hiện tại >= 90% + luyện thành công đan bậc trên >= 3 lần!
    can_promote = (
        rank < len(ALCHEMY_RANKS) - 1
        and best_cur_prof >= 90
        and best_cur_rate > 80
        and next_tier_successes >= 3
    )

    return {
        "best_cur_prof": best_cur_prof,
        "best_cur_rate": best_cur_rate,
        "next_tier_successes": next_tier_successes,
        "can_try_next_tier": can_try_next_tier,
        "can_promote": can_promote,
    }


def get_alchemy_status(player: Player) -> dict:
    mastery = _load_mastery(player)
    furnace = _get_equipped_furnace(player)
    inv_counts = _get_inventory_counts(player)
    rank = player.alchemy_rank or 0
    star = max(1, player.alchemy_star or 1)
    prog = _get_tier_progress(player, mastery, furnace)

    recipes_out = []
    for r in DAN_RECIPES:
        item_meta = ITEMS[r["code"]]
        m = mastery.get(r["code"], {})
        prof = int(m.get("proficiency", 0))
        succ = int(m.get("success_count", 0))
        rate = _calc_success_rate(player, r, m, furnace)

        if r["tier"] <= rank:
            unlocked = True
            lock_reason = ""
        elif r["tier"] == rank + 1 and prog["can_try_next_tier"]:
            unlocked = True
            lock_reason = ""
        elif r["tier"] == rank + 1:
            unlocked = False
            lock_reason = "Cần đan bậc hiện tại thuần thục ≥ 80% và tỉ lệ thành đan > 80%"
        else:
            req_title = ALCHEMY_RANKS[r["tier"]]["name"]
            unlocked = False
            lock_reason = f"Cần đạt bậc Luyện Đan [{req_title}]"

        mats_list = []
        has_all_mats = True
        for mat_code, need_qty in r["materials"].items():
            have_qty = inv_counts.get(mat_code, 0)
            if have_qty < need_qty:
                has_all_mats = False
            mats_list.append(
                {
                    "code": mat_code,
                    "name": ITEMS[mat_code]["name"],
                    "need": need_qty,
                    "have": have_qty,
                }
            )

        recipes_out.append(
            {
                "code": r["code"],
                "name": item_meta["name"],
                "tier": r["tier"],
                "tier_name": ALCHEMY_RANKS[r["tier"]]["name"],
                "realm_label": r["realm_label"],
                "desc": item_meta["desc"],
                "cost_stamina": r["cost_stamina"],
                "proficiency": prof,
                "success_count": succ,
                "success_rate": rate,
                "unlocked": unlocked,
                "lock_reason": lock_reason,
                "materials": mats_list,
                "has_all_mats": has_all_mats,
                "has_thunder_tribulation": r["tier"] >= 2,
            }
        )

    next_rank_name = ALCHEMY_RANKS[rank + 1]["name"] if rank + 1 < len(ALCHEMY_RANKS) else None

    return {
        "rank": rank,
        "star": star,
        "title": get_alchemy_title(rank, star),
        "next_rank_name": next_rank_name,
        "furnace": {
            "code": furnace["code"],
            "name": furnace["name"],
            "rarity": furnace["rarity"],
            "rate_bonus": furnace["rate_bonus"],
            "quality_bonus": furnace["quality_bonus"],
            "thunder_resist": furnace["thunder_resist"],
        }
        if furnace
        else None,
        "progress": prog,
        "recipes": recipes_out,
    }


def _roll_pill_quality(proficiency: int, furnace: dict, rank: int, tier: int) -> str:
    """Quay 6 phẩm chất đan (Hạ -> Tiên): phẩm chất càng cao càng khó ra!"""
    q_bonus = furnace.get("quality_bonus", 0)
    mastery_power = proficiency + q_bonus + max(0, (rank - tier) * 18)

    # Trọng số cơ bản cho [ha, trung, thuong, cuc, thien, tien]
    w_ha = max(5, 55 - mastery_power * 0.35)
    w_trung = max(12, 35 - mastery_power * 0.10)
    w_thuong = max(8, 12 + mastery_power * 0.18)
    w_cuc = max(2, 2 + max(0, mastery_power - 35) * 0.14)
    w_thien = max(0.5, max(0, mastery_power - 65) * 0.08)
    w_tien = max(0.1, max(0, mastery_power - 95) * 0.035)

    return random.choices(
        PILL_QUALITY_ORDER,
        weights=[w_ha, w_trung, w_thuong, w_cuc, w_thien, w_tien],
        k=1,
    )[0]


def craft_dan(db: Session, player: Player, recipe_code: str) -> dict:
    recipe = next((r for r in DAN_RECIPES if r["code"] == recipe_code), None)
    if not recipe or recipe_code not in ITEMS:
        return {"error": "Đan phương không tồn tại."}

    furnace = _get_equipped_furnace(player)
    if not furnace:
        return {"error": "Chưa trang bị Lò Luyện Đan! Hãy mua ở Vạn Bảo Các hoặc tự rèn ở Luyện Khí rồi Trang Bị trong Túi Càn Khôn."}

    mastery = _load_mastery(player)
    rank = player.alchemy_rank or 0
    prog = _get_tier_progress(player, mastery, furnace)

    if recipe["tier"] > rank + 1:
        return {"error": f"Cấp Luyện Đan chưa đủ! Cần đạt bậc {ALCHEMY_RANKS[recipe['tier']]['name']}."}
    if recipe["tier"] == rank + 1 and not prog["can_try_next_tier"]:
        return {"error": "Chưa thể vượt cấp luyện đan! Cần luyện thuần thục đan bậc hiện tại ≥ 80% và tỉ lệ thành đan > 80%."}

    if player.stamina < recipe["cost_stamina"]:
        return {"error": f"Không đủ Thể Lực (cần {recipe['cost_stamina']}, hiện có {player.stamina}). Hãy Điều Tức trước."}

    # Kiểm tra & trừ nguyên vật liệu
    inv_counts = _get_inventory_counts(player)
    for mat_code, need_qty in recipe["materials"].items():
        if inv_counts.get(mat_code, 0) < need_qty:
            mat_name = ITEMS[mat_code]["name"]
            return {"error": f"Thiếu nguyên liệu [{mat_name}] (cần {need_qty}, hiện có {inv_counts.get(mat_code, 0)}). Hãy mua ở Vạn Bảo Các hoặc đi Bí Cảnh kiếm!"}

    for mat_code, need_qty in recipe["materials"].items():
        remaining = need_qty
        rows = (
            db.query(InventoryItem)
            .filter(InventoryItem.player_id == player.id, InventoryItem.item_code == mat_code)
            .all()
        )
        for row in rows:
            if remaining <= 0:
                break
            take = min(row.quantity, remaining)
            row.quantity -= take
            remaining -= take
            if row.quantity <= 0:
                db.delete(row)

    player.stamina -= recipe["cost_stamina"]

    entry = mastery.get(recipe_code, {"proficiency": 0, "success_count": 0, "attempts": 0})
    final_rate = _calc_success_rate(player, recipe, entry, furnace)
    entry["attempts"] = int(entry.get("attempts", 0)) + 1

    success = random.randint(1, 100) <= final_rate
    item_meta = ITEMS[recipe_code]

    if success:
        entry["success_count"] = int(entry.get("success_count", 0)) + 1
        entry["proficiency"] = min(100, int(entry.get("proficiency", 0)) + 14)

        q_code = _roll_pill_quality(entry["proficiency"], furnace, rank, recipe["tier"])
        q_info = PILL_QUALITIES[q_code]
        impurity = random.randint(q_info["impurity_min"], q_info["impurity_max"])
        thunder_forged = False
        thunder_msg = ""

        # Đan bậc cao (Đại Sư trở lên: tier >= 2) đạt phẩm chất Cực/Thiên/Tiên sẽ giáng ĐAN LÔI KIẾP!
        if recipe["tier"] >= 2 and q_code in ("cuc", "thien", "tien"):
            has_thunder_elem = any(e in (player.elements or "") for e in ("Lôi", "Vô"))
            resist = 52 + furnace.get("thunder_resist", 0) + (18 if has_thunder_elem else 0) + min(15, player.realm_index * 2)
            if random.randint(1, 100) <= min(95, resist):
                thunder_forged = True
                impurity = max(0, impurity - 4)
                thunder_msg = " ⚡ Đan Lôi Kiếp giáng xuống tôi luyện thành công! Dược lực tăng thêm +20%!"
            else:
                # Không chịu nổi Đan Lôi -> giáng 1 phẩm chất
                idx = PILL_QUALITY_ORDER.index(q_code)
                q_code = PILL_QUALITY_ORDER[max(0, idx - 1)]
                q_info = PILL_QUALITIES[q_code]
                impurity = random.randint(q_info["impurity_min"], q_info["impurity_max"])
                thunder_msg = f" ⚡ Đan Lôi Kiếp quá mạnh, viên đan bị chấn thương giáng xuống [{q_info['name']}]!"

        add_item_to_inventory(
            db,
            player,
            recipe_code,
            qty=1,
            quality_code=q_code,
            impurity=impurity,
            thunder_forged=thunder_forged,
        )

        # Tự động tăng Tinh (1 -> 9 Tinh) trong cùng cấp khi luyện thuần thục đan bậc hiện tại
        mastery[recipe_code] = entry
        _save_mastery(player, mastery)
        new_prog = _get_tier_progress(player, mastery, furnace)
        star_up_msg = ""
        if new_prog["best_cur_rate"] > 80:
            target_star = min(9, 1 + int(new_prog["best_cur_prof"] // 11))
            if target_star > (player.alchemy_star or 1):
                player.alchemy_star = target_star
                star_up_msg = f" 🌟 Đan đạo tinh tiến lên [{get_alchemy_title(rank, target_star)}]!"

        msg = (
            f"🔥 Thành đan! Luyện ra [{item_meta['name']} — {q_info['name']}] "
            f"(Tạp chất {impurity}%, Hiệu quả {int(q_info['mult'] * 100)}%). "
            f"Thuần thục: {entry['proficiency']}%.{thunder_msg}{star_up_msg}"
        )
        add_log(db, player, "vat_pham", msg)
        db.commit()
        db.refresh(player)
        return {"success": True, "quality": q_info["name"], "impurity": impurity, "thunder_forged": thunder_forged, "message": msg}

    # Thất bại vẫn tăng +6% độ thuần thục nhờ rút kinh nghiệm!
    entry["proficiency"] = min(100, int(entry.get("proficiency", 0)) + 6)
    mastery[recipe_code] = entry
    _save_mastery(player, mastery)
    msg = (
        f"💨 Lò đan bốc khói, luyện [{item_meta['name']}] thất bại (tỉ lệ {final_rate}%). "
        f"Rút kinh nghiệm hỏa hầu: Thuần thục tăng lên {entry['proficiency']}%."
    )
    add_log(db, player, "vat_pham", msg)
    db.commit()
    db.refresh(player)
    return {"success": False, "message": msg}


def promote_alchemy_rank(db: Session, player: Player) -> dict:
    rank = player.alchemy_rank or 0
    if rank >= len(ALCHEMY_RANKS) - 1:
        return {"error": "Đạo hữu đã đạt đỉnh phong Đan Đế!"}

    furnace = _get_equipped_furnace(player)
    mastery = _load_mastery(player)
    prog = _get_tier_progress(player, mastery, furnace)

    if not prog["can_promote"]:
        return {
            "error": (
                f"Chưa đủ điều kiện thăng cấp! Cần: đan bậc hiện tại thuần thục ≥ 90% (hiện {prog['best_cur_prof']}%), "
                f"tỉ lệ thành đan > 80% (hiện {prog['best_cur_rate']}%), và luyện thành công đan bậc trên ≥ 3 lần "
                f"(hiện {prog['next_tier_successes']}/3)."
            )
        }

    player.alchemy_rank = rank + 1
    player.alchemy_star = 1
    new_title = get_alchemy_title(player.alchemy_rank, player.alchemy_star)
    msg = f"🏆 Chúc mừng! Đan đạo đột phá, chính thức tấn thăng [{new_title}]!"
    add_log(db, player, "dot_pha", msg)
    db.commit()
    db.refresh(player)
    return {"success": True, "new_title": new_title, "message": msg}
