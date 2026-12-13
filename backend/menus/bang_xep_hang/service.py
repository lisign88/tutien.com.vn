"""Cành Backend: Menu Thiên Kiêu Bảng (Bảng Xếp Hạng)."""

from sqlalchemy import desc
from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.world_data import APTITUDES, SECTS, get_realm_display


def get_leaderboard(db: Session, limit: int = 25) -> list[dict]:
    top_players = (
        db.query(Player)
        .order_by(desc(Player.realm_index), desc(Player.realm_stage), desc(Player.tu_vi))
        .limit(limit)
        .all()
    )
    rows = []
    for idx, p in enumerate(top_players):
        apt = APTITUDES.get(p.aptitude_code or "ha", APTITUDES["ha"])
        rows.append(
            {
                "rank": idx + 1,
                "dao_hieu": p.dao_hieu,
                "realm_display": get_realm_display(p.realm_index, max(1, p.realm_stage)),
                "aptitude_name": p.aptitude_name or apt["title"],
                "aptitude_color": apt["color"],
                "elements": p.elements or "",
                "sect_name": SECTS.get(p.sect_code, SECTS["tan_tu"])["name"],
                "truc_co_peak": p.truc_co_peak or 0,
                "kim_dan_peak": p.kim_dan_peak or 0,
                "wins": p.wins,
            }
        )
    return rows
