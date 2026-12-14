"""Cành Backend: Menu Túi Càn Khôn (Phục Dụng 7 Nhóm Đan theo Phẩm Chất & Trang Bị)."""

from sqlalchemy.orm import Session

from backend.core.models import InventoryItem, Player
from backend.core.player_service import add_log, compute_effective_stats
from backend.core.world_data import ITEMS, PILL_QUALITIES, REALMS


def use_item(db: Session, player: Player, inventory_id: int) -> dict:
    inv = (
        db.query(InventoryItem)
        .filter(InventoryItem.id == inventory_id, InventoryItem.player_id == player.id)
        .first()
    )
    if not inv or inv.quantity <= 0:
        return {"error": "Vật phẩm không tồn tại trong Túi Càn Khôn."}
    if inv.item_type != "dan_duoc":
        return {"error": "Chỉ có thể phục dụng Đan Dược. Pháp Bảo, Công Pháp và Lò Luyện hãy chọn Trang Bị."}

    meta = ITEMS.get(inv.item_code, {})

    # Kiểm tra yêu cầu Cảnh Giới (vd: Đan Tăng Thần Thức yêu cầu Nguyên Anh trở lên!)
    min_realm_use = meta.get("min_realm_use", 0)
    if player.realm_index < min_realm_use:
        req_name = REALMS[min_realm_use]["name"]
        return {"error": f"Cảnh giới chưa đủ! Phải đạt [{req_name}] trở lên mới chịu nổi dược lực của [{meta['name']}]."}

    # Kiểm tra yêu cầu Công Pháp Đặc Biệt (Nhóm 7: Đan Đặc Biệt)
    req_cp = meta.get("required_cong_phap")
    if req_cp:
        has_equipped_cp = any(
            i.item_code == req_cp and i.is_equipped for i in player.inventory
        )
        if not has_equipped_cp:
            cp_name = ITEMS.get(req_cp, {}).get("name", req_cp)
            return {"error": f"Đan dược đặc biệt! Bạn phải đang trang bị công pháp [{cp_name}] mới có thể phục dụng [{meta['name']}]."}

    # Tính hệ số theo Phẩm Chất Đan + thưởng Đan Lôi Kiếp (+20%)
    q_info = PILL_QUALITIES.get(inv.quality_code or "", None)
    mult = q_info["mult"] if q_info else 1.0
    if inv.thunder_forged:
        mult *= 1.20

    effects = []

    if meta.get("tu_vi"):
        gain_tv = max(1, int(meta["tu_vi"] * mult))
        player.tu_vi = min(player.max_tu_vi, player.tu_vi + gain_tv)
        effects.append(f"+{gain_tv:,} Tu Vi")

    if meta.get("breakthrough_bonus"):
        gain_bt = max(1, int(meta["breakthrough_bonus"] * mult))
        player.breakthrough_bonus = min(75, player.breakthrough_bonus + gain_bt)
        effects.append(f"+{gain_bt}% Đột Phá")

    if meta.get("perm_atk"):
        gain_atk = max(1, int(meta["perm_atk"] * mult))
        player.atk += gain_atk
        effects.append(f"+{gain_atk:,} Công Kích vĩnh viễn")

    if meta.get("perm_def"):
        gain_def = max(1, int(meta["perm_def"] * mult))
        player.defense += gain_def
        effects.append(f"+{gain_def:,} Phòng Thủ vĩnh viễn")

    if meta.get("perm_hp"):
        gain_hp = max(1, int(meta["perm_hp"] * mult))
        player.max_hp += gain_hp
        effects.append(f"+{gain_hp:,} HP tối đa")

    if meta.get("perm_than_thuc"):
        gain_tt = max(1, int(meta["perm_than_thuc"] * mult))
        player.than_thuc = (player.than_thuc or 10) + gain_tt
        effects.append(f"+{gain_tt} Thần Thức")

    if meta.get("enlightenment_turns"):
        turns = max(1, int(meta["enlightenment_turns"] * min(1.5, max(0.8, mult))))
        e_mult = meta.get("enlightenment_mult", 200)
        player.enlightenment_turns = (player.enlightenment_turns or 0) + turns
        player.enlightenment_mult = max(player.enlightenment_mult or 100, e_mult)
        effects.append(f"Ngộ Đạo x{e_mult / 100:.0f} Tu Vi ({turns} lượt)")

    if meta.get("cure_debuff"):
        if (player.debuff_battles or 0) > 0:
            player.debuff_battles = 0
            player.debuff_pct = 0
            effects.append("Giải trừ Suy Yếu")

    if meta.get("heal_full"):
        player.hp = compute_effective_stats(player)["effective_max_hp"]
        effects.append("Hồi đầy Sinh Lực")

    if meta.get("stamina_full"):
        player.stamina = player.max_stamina
        effects.append("Hồi đầy Thể Lực")
    elif meta.get("stamina"):
        gain_st = max(1, int(meta["stamina"] * mult))
        player.stamina = min(player.max_stamina, player.stamina + gain_st)
        effects.append(f"+{gain_st} Thể Lực")

    # Nhóm 6: Đan tăng lực chiến tạm thời (có tác dụng phụ!)
    if meta.get("temp_atk_pct"):
        atk_pct = int(meta["temp_atk_pct"] * min(1.35, max(0.8, mult)))
        battles = meta.get("temp_buff_battles", 3)
        hp_cost_pct = meta.get("hp_cost_pct", 25)
        hp_loss = int(player.hp * hp_cost_pct / 100)
        player.hp = max(1, player.hp - hp_loss)
        player.temp_atk_pct = atk_pct
        player.temp_buff_battles = battles
        player.debuff_battles = meta.get("side_debuff_battles", 2)
        player.debuff_pct = meta.get("side_debuff_pct", 25)
        effects.append(f"+{atk_pct}% Công Kích ({battles} trận)")
        effects.append(f"Tác dụng phụ: -{hp_loss:,} HP & Suy Yếu {player.debuff_battles} trận sau đó")

    inv.quantity -= 1
    if inv.quantity <= 0:
        db.delete(inv)

    msg = f"Phục dụng [{inv.item_name}]: {', '.join(effects)}."
    add_log(db, player, "vat_pham", msg)
    db.commit()
    db.refresh(player)
    return {"message": msg}


def toggle_equip(db: Session, player: Player, inventory_id: int) -> dict:
    inv = (
        db.query(InventoryItem)
        .filter(InventoryItem.id == inventory_id, InventoryItem.player_id == player.id)
        .first()
    )
    if not inv:
        return {"error": "Vật phẩm không tồn tại."}
    if inv.item_type not in ("phap_bao", "cong_phap", "lo_luyen"):
        return {"error": "Vật phẩm này không thể trang bị."}

    if inv.is_equipped:
        inv.is_equipped = False
        msg = f"Đã gỡ trang bị [{inv.item_name}]."
    else:
        for other in player.inventory:
            if other.item_type == inv.item_type and other.is_equipped:
                other.is_equipped = False
        inv.is_equipped = True
        msg = f"Đã trang bị [{inv.item_name}]!"

    add_log(db, player, "vat_pham", msg)
    db.commit()
    db.refresh(player)
    return {"message": msg}
