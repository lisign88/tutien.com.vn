from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.menus.dong_phu.service import breakthrough, cultivate, meditate
from backend.menus.dong_phu.luyen_dan import craft_dan, list_dan_recipes
from backend.menus.dong_phu.luyen_vo import list_martial_drills, train_martial
from backend.menus.dong_phu.luyen_khi import forge_artifact, list_forge_recipes

router = APIRouter(prefix="/api/dong-phu", tags=["Menu: Động Phủ"])


class BreakthroughRequest(BaseModel):
    advance_major: bool = False


class ActionCodeRequest(BaseModel):
    code: str


# --- 1. Bế Quan Tu Luyện ---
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


# --- 2. Luyện Đan (Đan Phòng) ---
@router.get("/luyen-dan/recipes")
def api_dan_recipes(player: Player = Depends(get_current_player)):
    return {"recipes": list_dan_recipes(player)}


@router.post("/luyen-dan/craft")
def api_craft_dan(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = craft_dan(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}


# --- 3. Luyện Võ (Diễn Võ Trường) ---
@router.get("/luyen-vo/drills")
def api_martial_drills():
    return {"drills": list_martial_drills()}


@router.post("/luyen-vo/train")
def api_train_martial(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = train_martial(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}


# --- 4. Luyện Khí (Khí Phòng) ---
@router.get("/luyen-khi/recipes")
def api_forge_recipes(player: Player = Depends(get_current_player)):
    return {"recipes": list_forge_recipes(player)}


@router.post("/luyen-khi/forge")
def api_forge_artifact(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = forge_artifact(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player)}
