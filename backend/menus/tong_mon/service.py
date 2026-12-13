"""Cành Backend: Menu Tông Môn."""

from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_log
from backend.core.world_data import REALMS, SECTS


def list_sects() -> list[dict]:
    result = []
    for s in SECTS.values():
        req_realm = REALMS[min(s["min_realm"], len(REALMS) - 1)]
        result.append(
            {
                **s,
                "min_realm_name": f"Cấp {req_realm['level']} · {req_realm['name']}",
            }
        )
    return result


def join_sect(db: Session, player: Player, sect_code: str) -> dict:
    sect = SECTS.get(sect_code)
    if not sect:
        return {"error": "Tông môn không tồn tại."}
    if player.realm_index < sect["min_realm"]:
        req_name = REALMS[sect["min_realm"]]["name"]
        return {"error": f"Cần đạt cảnh giới {req_name} trở lên mới có thể bái nhập {sect['name']}."}

    player.sect_code = sect_code
    msg = f"Đạo hữu đã bái nhập [{sect['name']}]!"
    add_log(db, player, "tong_mon", msg)
    db.commit()
    db.refresh(player)
    return {"message": msg}
