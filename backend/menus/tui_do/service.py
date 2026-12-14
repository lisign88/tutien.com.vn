"""Cành Backend: Menu Túi Càn Khôn (Phục Dụng Đan theo Phẩm Chất & Trang Bị Pháp Bảo / Công Pháp / Lò Luyện)."""

from sqlalchemy.orm import Session

from backend.core.models import InventoryItem, Player
from backend.core.player_service import add_log, compute_effective_stats
from backend.core.world_data import ITEMS, PILL_QUALITIES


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
    eff = compute_effective_stats(player)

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
        effects.append(f"+{gain_bt}% tỉ lệ Đột Phá")
    if meta.get("perm_atk"):
        gain_atk = max(1, int(meta["perm_atk"] * mult))
        player.atk += gain_atk
        effects.append(f"+{gain_atk:,} Công Kích vĩnh viễn")
    if meta.get("perm_hp"):
        gain_hp = max(1, int(meta["perm_hp"] * mult))
        player.max_hp += gain_hp
        effects.append(f"+{gain_hp:,} HP tối đa")
    if meta.get("heal_full"):
        player.hp = compute_effective_stats(player)["effective_max_hp"]
        effects.append("Hồi đầy Sinh Lực")
    if meta.get("stamina"):
        gain_st = max(1, int(meta["stamina"] * mult))
        player.stamina = min(player.max_stamina, player.stamina + gain_st)
        effects.append(f"+{gain_st} Thể Lực")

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
