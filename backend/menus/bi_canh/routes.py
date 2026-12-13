from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.menus.bi_canh.service import explore_dungeon, list_dungeons

router = APIRouter(prefix="/api/bi-canh", tags=["Menu: Bí Cảnh"])


class ExploreRequest(BaseModel):
    dungeon_code: str


@router.get("/list")
def api_list_dungeons():
    return {"dungeons": list_dungeons()}


@router.post("/explore")
def api_explore(req: ExploreRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = explore_dungeon(db, player, req.dungeon_code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}
