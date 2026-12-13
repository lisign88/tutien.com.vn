from fastapi import HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from backend.core.models import CultivationLog, Player
from backend.core.player_service import add_item_to_inventory, add_log, serialize_player
from backend.core.security import create_session_token, hash_password, verify_password
from backend.core.world_data import calc_max_tu_vi, roll_aptitude_and_elements


def register_player(db: Session, username: str, password: str, dao_hieu: str) -> dict:
    clean_user = username.strip().lower()
    if db.query(Player).filter(Player.username == clean_user).first():
        raise HTTPException(status_code=400, detail="Tên tài khoản đã tồn tại.")

    rolled = roll_aptitude_and_elements()
    player = Player(
        username=clean_user,
        password_hash=hash_password(password),
        dao_hieu=dao_hieu.strip(),
        aptitude_code=rolled["aptitude_code"],
        aptitude_name=rolled["aptitude_name"],
        elements=rolled["elements_str"],
        linh_can=rolled["linh_can"],
        linh_can_bonus=rolled["linh_can_bonus"],
        realm_index=0,
        realm_stage=1,
        max_tu_vi=calc_max_tu_vi(0, 1),
    )
    db.add(player)
    db.flush()

    add_item_to_inventory(db, player, "tu_khi_dan", 2)
    add_item_to_inventory(db, player, "hoi_xuan_dan", 2)
    add_log(
        db,
        player,
        "tu_luyen",
        f"Đạo hữu {player.dao_hieu} bước vào Tiên Đồ! Thức tỉnh [{rolled['linh_can']}] (Tốc độ tu luyện {rolled['linh_can_bonus']}%).",
    )
    db.commit()
    db.refresh(player)

    return {"token": create_session_token(player.id), "player": serialize_player(player)}


def login_player(db: Session, username: str, password: str) -> dict:
    clean_user = username.strip().lower()
    player = db.query(Player).filter(Player.username == clean_user).first()
    if not player or not verify_password(password, player.password_hash):
        raise HTTPException(status_code=401, detail="Sai tên tài khoản hoặc mật khẩu.")
    return {"token": create_session_token(player.id), "player": serialize_player(player)}


def get_player_logs(db: Session, player: Player) -> list[dict]:
    logs = (
        db.query(CultivationLog)
        .filter(CultivationLog.player_id == player.id)
        .order_by(desc(CultivationLog.id))
        .limit(40)
        .all()
    )
    return [
        {
            "id": l.id,
            "category": l.category,
            "message": l.message,
            "created_at": l.created_at.isoformat() if l.created_at else "",
        }
        for l in logs
    ]
