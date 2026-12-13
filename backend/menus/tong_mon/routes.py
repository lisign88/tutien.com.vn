from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.menus.tong_mon.service import join_sect, list_sects

router = APIRouter(prefix="/api/tong-mon", tags=["Menu: Tông Môn"])


class JoinSectRequest(BaseModel):
    sect_code: str


@router.get("/list")
def api_list_sects():
    return {"sects": list_sects()}


@router.post("/join")
def api_join_sect(req: JoinSectRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = join_sect(db, player, req.sect_code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}
