from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.menus.bang_xep_hang.service import get_leaderboard

router = APIRouter(prefix="/api/bang-xep-hang", tags=["Menu: Thiên Kiêu Bảng"])


@router.get("/top")
def api_leaderboard(db: Session = Depends(get_db)):
    return {"leaderboard": get_leaderboard(db)}
