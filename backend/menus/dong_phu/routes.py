from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models import Player
from backend.core.player_service import serialize_player
from backend.core.security import get_current_player
from backend.menus.dong_phu.service import breakthrough, cultivate, meditate
from backend.menus.dong_phu.luyen_dan import craft_dan, get_alchemy_status, promote_alchemy_rank
from backend.menus.dong_phu.luyen_vo import (
    activate_martial,
    comprehend_martial,
    get_martial_status,
    learn_martial,
    practice_martial,
)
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
@router.get("/luyen-dan/status")
def api_alchemy_status(player: Player = Depends(get_current_player)):
    return get_alchemy_status(player)


@router.post("/luyen-dan/craft")
def api_craft_dan(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = craft_dan(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player), "alchemy": get_alchemy_status(player)}


@router.post("/luyen-dan/promote")
def api_promote_alchemy(player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = promote_alchemy_rank(db, player)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player), "alchemy": get_alchemy_status(player)}


# --- 3. Luyện Võ (Diễn Võ Trường: Công Pháp, Võ Học, Pháp Thuật, Thần Thông) ---
@router.get("/luyen-vo/status")
def api_martial_status(player: Player = Depends(get_current_player)):
    return get_martial_status(player)


@router.post("/luyen-vo/learn")
def api_learn_martial(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = learn_martial(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player), "martial": get_martial_status(player)}


@router.post("/luyen-vo/activate")
def api_activate_martial(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = activate_martial(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player), "martial": get_martial_status(player)}


@router.post("/luyen-vo/practice")
def api_practice_martial(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = practice_martial(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player), "martial": get_martial_status(player)}


@router.post("/luyen-vo/comprehend")
def api_comprehend_martial(req: ActionCodeRequest, player: Player = Depends(get_current_player), db: Session = Depends(get_db)):
    result = comprehend_martial(db, player, req.code)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"result": result, "player": serialize_player(player), "martial": get_martial_status(player)}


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
