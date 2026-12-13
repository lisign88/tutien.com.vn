from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.menus.van_bao_cac.service import buy_item, list_shop_items

router = APIRouter(prefix="/api/van-bao-cac", tags=["Menu: Vạn Bảo Các"])


class ShopBuyRequest(BaseModel):
    item_code: str


@router.get("/items")
def api_shop_items():
    return {"items": list_shop_items()}


@router.post("/buy")
def api_buy_item(req: ShopBuyRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = buy_item(db, player, req.item_code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}
