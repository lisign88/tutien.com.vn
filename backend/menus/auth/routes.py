from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.core.database import check_db_connection, get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.core.world_data import APTITUDES, ELEMENTS_INFO, REALMS
from backend.menus.auth.service import get_player_logs, login_player, register_player

router = APIRouter(prefix="/api", tags=["Menu: Đăng Nhập & Hồ Sơ"])


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=4, max_length=64)
    dao_hieu: str = Field(..., min_length=2, max_length=40)


class LoginRequest(BaseModel):
    username: str
    password: str


@router.get("/health")
def health_check():
    ok, msg = check_db_connection()
    return {"status": "ok" if ok else "error", "database": "PostgreSQL", "message": msg}


@router.get("/world/codex")
def get_world_codex():
    """Trả về thông tin 10 Nguyên Tố, 6 Tư Chất và 30 Cảnh Giới."""
    return {
        "elements": list(ELEMENTS_INFO.values()),
        "aptitudes": list(APTITUDES.values()),
        "realms": [
            {
                "level": r["level"],
                "name": r["name"],
                "seal": r["seal"],
                "mode": r["mode"],
                "max_stage": r["max_stage"],
            }
            for r in REALMS
        ],
    }


@router.post("/auth/register")
def api_register(req: RegisterRequest, db: Session = Depends(get_db)):
    return register_player(db, req.username, req.password, req.dao_hieu)


@router.post("/auth/login")
def api_login(req: LoginRequest, db: Session = Depends(get_db)):
    return login_player(db, req.username, req.password)


@router.get("/player/me")
def api_me(player: Player = Depends(get_current_player)):
    return {"player": serialize_player(player)}


@router.get("/logs")
def api_logs(player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    return {"logs": get_player_logs(db, player)}
