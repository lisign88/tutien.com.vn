"""Dịch vụ nhân vật dùng chung cho các cành menu Backend."""

from sqlalchemy.orm import Session

from backend.core.models import CultivationLog, InventoryItem, Player
from backend.core.world_data import (
    APTITUDES,
    ELEMENTS_INFO,
    ITEMS,
    PILL_QUALITIES,
    REALMS,
    SECTS,
    get_alchemy_title,
    get_allowed_max_stage,
    get_realm_display,
    get_stage_label,
)


def add_log(db: Session, player: Player, category: str, message: str) -> None:
    db.add(CultivationLog(player_id=player.id, category=category, message=message))


def add_item_to_inventory(
    db: Session,
    player: Player,
    item_code: str,
    qty: int = 1,
    quality_code: str = "",
    impurity: int = 0,
    thunder_forged: bool = False,
) -> InventoryItem:
    meta = ITEMS[item_code]
    existing = (
        db.query(InventoryItem)
        .filter(
            InventoryItem.player_id == player.id,
            InventoryItem.item_code == item_code,
            InventoryItem.quality_code == quality_code,
            InventoryItem.thunder_forged == thunder_forged,
        )
        .first()
    )
    if existing:
        existing.quantity += qty
        return existing

    display_name = meta["name"]
    rarity = meta["rarity"]
    if quality_code and quality_code in PILL_QUALITIES:
        q = PILL_QUALITIES[quality_code]
        thunder_tag = " [Lôi Kiếp]" if thunder_forged else ""
        display_name = f"{meta['name']} ({q['name']}{thunder_tag})"
        rarity = f"{q['name']} · Tạp chất {impurity}%"

    new_item = InventoryItem(
        player_id=player.id,
        item_code=item_code,
        item_name=display_name,
        item_type=meta["type"],
        rarity=rarity,
        quantity=qty,
        is_equipped=False,
        quality_code=quality_code,
        impurity=impurity,
        thunder_forged=thunder_forged,
    )
    db.add(new_item)
    return new_item


def compute_effective_stats(player: Player) -> dict:
    from backend.menus.dong_phu.luyen_vo import compute_martial_bonuses

    sect = SECTS.get(player.sect_code, SECTS["tan_tu"])
    martial_b = compute_martial_bonuses(player)
    bonus_atk = martial_b["atk_bonus"]
    bonus_def = martial_b["def_bonus"]
    bonus_hp = martial_b["hp_bonus"]
    tu_vi_pct = sect["tu_vi_pct"] + martial_b["tu_vi_pct"]

    for inv in player.inventory:
        if inv.is_equipped and inv.item_code in ITEMS:
            meta = ITEMS[inv.item_code]
            bonus_atk += meta.get("atk", 0)
            bonus_def += meta.get("defense", 0)
            bonus_hp += meta.get("hp", 0)
            tu_vi_pct += meta.get("tu_vi_pct", 0)

    total_atk = int((player.atk + bonus_atk) * (1 + sect["atk_pct"] / 100))
    total_def = max(1, int((player.defense + bonus_def) * (1 + sect["def_pct"] / 100)))

    # Áp dụng Buff Lực Chiến tạm thời hoặc Trạng thái Suy Yếu (tác dụng phụ của đan)
    if (player.temp_buff_battles or 0) > 0 and (player.temp_atk_pct or 0) > 0:
        total_atk = int(total_atk * (1 + player.temp_atk_pct / 100))
    elif (player.debuff_battles or 0) > 0 and (player.debuff_pct or 0) > 0:
        total_atk = max(1, int(total_atk * (1 - player.debuff_pct / 100)))
        total_def = max(1, int(total_def * (1 - player.debuff_pct / 100)))

    total_max_hp = player.max_hp + bonus_hp
    cultivation_multiplier = (player.linh_can_bonus / 100.0) * (1 + tu_vi_pct / 100.0)
    if (player.enlightenment_turns or 0) > 0 and (player.enlightenment_mult or 100) > 100:
        cultivation_multiplier *= player.enlightenment_mult / 100.0

    from backend.menus.dong_phu.luyen_vo import get_martial_status

    m_status = get_martial_status(player)

    return {
        "effective_atk": total_atk,
        "effective_def": total_def,
        "effective_max_hp": total_max_hp,
        "cultivation_multiplier": round(cultivation_multiplier, 2),
        "sect_name": sect["name"],
    }


def serialize_player(player: Player) -> dict:
    eff = compute_effective_stats(player)
    is_max_realm = player.realm_index >= len(REALMS)
    apt_code = player.aptitude_code or "ha"
    apt_info = APTITUDES.get(apt_code, APTITUDES["ha"])

    # Chuẩn hóa stage cũ (nếu tài khoản cũ có stage=0 thì xem như 1)
    stage = max(1, player.realm_stage)
    allowed_max_stage = get_allowed_max_stage(player.realm_index, apt_code, player.truc_co_peak or 0)

    can_breakthrough = (not is_max_realm) and (player.tu_vi >= player.max_tu_vi)
    can_advance_major_early = False
    next_stage_label = ""
    next_major_label = ""
    breakthrough_rate = 100

    if not is_max_realm:
        realm_cfg = REALMS[player.realm_index]
        base_rate = realm_cfg["breakthrough_rate"]
        min_break = realm_cfg["min_break_stage"]

        if stage < allowed_max_stage:
            next_stage_label = f"{realm_cfg['name']} {get_stage_label(player.realm_index, stage + 1)}"
            # Nếu đã đạt tầng 9 ở Luyện Thể / Trúc Cơ / Kim Đan mà vẫn còn tư chất lên tầng 10/11/12,
            # người chơi có quyền chọn: lên tiếp Cực Cảnh HOẶC đột phá thẳng Đại Cảnh Giới kế tiếp!
            if stage >= min_break and player.realm_index + 1 < len(REALMS):
                can_advance_major_early = True
                next_major_label = f"Cấp {REALMS[player.realm_index + 1]['level']} · {REALMS[player.realm_index + 1]['name']}"
            base_rate = min(98, base_rate + 8)
        else:
            if player.realm_index + 1 < len(REALMS):
                next_major_label = f"Cấp {REALMS[player.realm_index + 1]['level']} · {REALMS[player.realm_index + 1]['name']}"
            else:
                next_major_label = "Đạo Tổ Vĩnh Hằng"

        breakthrough_rate = min(99, base_rate + player.breakthrough_bonus)

    raw_elements = [e.strip() for e in (player.elements or "Kim,Mộc,Thủy,Hỏa,Thổ").split(",") if e.strip()]
    elements_detail = [
        {"name": e, "color": ELEMENTS_INFO.get(e, {}).get("color", "#e5c158")}
        for e in raw_elements
    ]

    inventory_data = []
    for inv in sorted(player.inventory, key=lambda x: (x.item_type, x.id)):
        meta = ITEMS.get(inv.item_code, {})
        q_info = PILL_QUALITIES.get(inv.quality_code or "", None)
        inventory_data.append(
            {
                "id": inv.id,
                "item_code": inv.item_code,
                "item_name": inv.item_name,
                "item_type": inv.item_type,
                "rarity": inv.rarity,
                "quantity": inv.quantity,
                "is_equipped": inv.is_equipped,
                "quality_code": inv.quality_code or "",
                "quality_color": q_info["color"] if q_info else "",
                "impurity": inv.impurity or 0,
                "thunder_forged": bool(inv.thunder_forged),
                "desc": meta.get("desc", ""),
            }
        )

    realm_seal = REALMS[player.realm_index]["seal"] if not is_max_realm else "道"
    alchemy_rank = player.alchemy_rank or 0
    alchemy_star = max(1, player.alchemy_star or 1)

    from backend.menus.dong_phu.luyen_vo import get_martial_status

    m_status = get_martial_status(player)

    return {
        "id": player.id,
        "username": player.username,
        "dao_hieu": player.dao_hieu,
        "aptitude_code": apt_code,
        "aptitude_name": player.aptitude_name or apt_info["title"],
        "aptitude_color": apt_info["color"],
        "elements": elements_detail,
        "linh_can": player.linh_can,
        "linh_can_bonus": player.linh_can_bonus,
        "sect_code": player.sect_code,
        "sect_name": eff["sect_name"],
        "realm_index": player.realm_index,
        "realm_stage": stage,
        "allowed_max_stage": allowed_max_stage,
        "luyen_the_peak": player.luyen_the_peak or 0,
        "truc_co_peak": player.truc_co_peak or 0,
        "kim_dan_peak": player.kim_dan_peak or 0,
        "realm_seal": realm_seal,
        "realm_display": get_realm_display(player.realm_index, stage),
        "tu_vi": player.tu_vi,
        "max_tu_vi": player.max_tu_vi,
        "hp": min(player.hp, eff["effective_max_hp"]),
        "max_hp": eff["effective_max_hp"],
        "atk": eff["effective_atk"],
        "defense": eff["effective_def"],
        "stamina": player.stamina,
        "max_stamina": player.max_stamina,
        "linh_thach": player.linh_thach,
        "cultivation_multiplier": eff["cultivation_multiplier"],
        "can_breakthrough": can_breakthrough,
        "can_advance_major_early": can_advance_major_early,
        "next_stage_label": next_stage_label,
        "next_major_label": next_major_label,
        "breakthrough_rate": breakthrough_rate,
        "breakthrough_bonus": player.breakthrough_bonus,
        "wins": player.wins,
        "losses": player.losses,
        "alchemy_rank": alchemy_rank,
        "alchemy_star": alchemy_star,
        "alchemy_title": get_alchemy_title(alchemy_rank, alchemy_star),
        "than_thuc": player.than_thuc or 10,
        "enlightenment_turns": player.enlightenment_turns or 0,
        "enlightenment_mult": player.enlightenment_mult or 100,
        "temp_atk_pct": player.temp_atk_pct or 0,
        "temp_buff_battles": player.temp_buff_battles or 0,
        "debuff_battles": player.debuff_battles or 0,
        "debuff_pct": player.debuff_pct or 0,
        "martial_active": m_status["active_summary"],
        "inventory": inventory_data,
    }
