"""Cành Backend: Menu Vạn Bảo Các (Cửa Hàng)."""

from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_item_to_inventory, add_log
from backend.core.world_data import ITEMS


def list_shop_items() -> list[dict]:
    return list(ITEMS.values())


def buy_item(db: Session, player: Player, item_code: str) -> dict:
    meta = ITEMS.get(item_code)
    if not meta:
        return {"error": "Vật phẩm không tồn tại trong Vạn Bảo Các."}
    if player.linh_thach < meta["price"]:
        return {"error": f"Không đủ Linh Thạch (cần {meta['price']:,}, hiện có {player.linh_thach:,})."}

    player.linh_thach -= meta["price"]
    add_item_to_inventory(db, player, item_code, 1)
    msg = f"Mua thành công [{meta['name']}] với giá {meta['price']:,} Linh Thạch."
    add_log(db, player, "vat_pham", msg)
    db.commit()
    db.refresh(player)
    return {"message": msg}
