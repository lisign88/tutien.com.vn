"""Cành Backend: Menu Túi Càn Khôn (Dùng Đan Dược & Trang Bị)."""

from sqlalchemy.orm import Session

from backend.core.models import InventoryItem, Player
from backend.core.player_service import add_log, compute_effective_stats
from backend.core.world_data import ITEMS


def use_item(db: Session, player: Player, inventory_id: int) -> dict:
    inv = (
        db.query(InventoryItem)
        .filter(InventoryItem.id == inventory_id, InventoryItem.player_id == player.id)
        .first()
    )
    if not inv or inv.quantity <= 0:
        return {"error": "Vật phẩm không tồn tại trong Túi Càn Khôn."}
    if inv.item_type != "dan_duoc":
        return {"error": "Chỉ có thể phục dụng Đan Dược. Pháp Bảo và Công Pháp hãy chọn Trang Bị."}

    meta = ITEMS.get(inv.item_code, {})
    eff = compute_effective_stats(player)
    effects = []

    if meta.get("tu_vi"):
        player.tu_vi = min(player.max_tu_vi, player.tu_vi + meta["tu_vi"])
        effects.append(f"+{meta['tu_vi']:,} Tu Vi")
    if meta.get("breakthrough_bonus"):
        player.breakthrough_bonus = min(60, player.breakthrough_bonus + meta["breakthrough_bonus"])
        effects.append(f"+{meta['breakthrough_bonus']}% tỉ lệ Đột Phá")
    if meta.get("heal_full"):
        player.hp = eff["effective_max_hp"]
        effects.append("Hồi đầy Sinh Lực")
    if meta.get("stamina"):
        player.stamina = min(player.max_stamina, player.stamina + meta["stamina"])
        effects.append(f"+{meta['stamina']} Thể Lực")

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
    if inv.item_type not in ("phap_bao", "cong_phap"):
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
