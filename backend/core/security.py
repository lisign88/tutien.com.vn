import hashlib
import hmac
import secrets
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session, joinedload

from backend.core.config import SECRET_KEY
from backend.core.database import get_db
from backend.core.models import Player


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, hex_dk = stored_hash.split("$", 1)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
        return hmac.compare_digest(dk.hex(), hex_dk)
    except ValueError:
        return False


def create_session_token(player_id: int) -> str:
    sig = hmac.new(SECRET_KEY.encode("utf-8"), str(player_id).encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{player_id}.{sig}"


def verify_session_token(token: str) -> int | None:
    try:
        pid_str, sig = token.split(".", 1)
        expected = hmac.new(SECRET_KEY.encode("utf-8"), pid_str.encode("utf-8"), hashlib.sha256).hexdigest()
        if hmac.compare_digest(sig, expected):
            return int(pid_str)
    except (ValueError, AttributeError):
        return None
    return None


def get_current_player(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Player:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Chưa đăng nhập. Vui lòng đăng nhập đạo hữu.")
    token = authorization.removeprefix("Bearer ").strip()
    player_id = verify_session_token(token)
    if not player_id:
        raise HTTPException(status_code=401, detail="Phiên đăng nhập không hợp lệ.")
    player = (
        db.query(Player)
        .options(joinedload(Player.inventory))
        .filter(Player.id == player_id)
        .first()
    )
    if not player:
        raise HTTPException(status_code=401, detail="Không tìm thấy nhân vật.")
    return player
