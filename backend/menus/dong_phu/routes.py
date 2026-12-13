from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.menus.dong_phu.service import breakthrough, cultivate, meditate

router = APIRouter(prefix="/api/dong-phu", tags=["Menu: Động Phủ"])


class BreakthroughRequest(BaseModel):
    advance_major: bool = False


@router.post("/cultivate")
def api_cultivate(player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = cultivate(db, player)
    return {"result": result, "player": serialize_player(player)}


@router.post("/breakthrough")
def api_breakthrough(
    req: BreakthroughRequest | None = None,
    player: Player = Depends(get_current_player),
    db: Session = Depends(get_db),
):
    advance_major = req.advance_major if req else False
    result = breakthrough(db, player, advance_major=advance_major)
    return {"result": result, "player": serialize_player(player)}


@router.post("/meditate")
def api_meditate(player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = meditate(db, player)
    return {"result": result, "player": serialize_player(player)}
