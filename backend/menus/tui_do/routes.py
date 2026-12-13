from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.menus.tui_do.service import toggle_equip, use_item

router = APIRouter(prefix="/api/tui-do", tags=["Menu: Túi Càn Khôn"])


class InventoryActionRequest(BaseModel):
    inventory_id: int


@router.post("/use")
def api_use_item(req: InventoryActionRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = use_item(db, player, req.inventory_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}


@router.post("/equip")
def api_equip_item(req: InventoryActionRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = toggle_equip(db, player, req.inventory_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}
