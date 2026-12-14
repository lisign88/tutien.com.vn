"""Cành Backend: Menu Bí Cảnh (Đánh Yêu Thú)."""

import random
from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_item_to_inventory, add_log, compute_effective_stats
from backend.core.world_data import DUNGEONS, ITEMS, REALMS


def list_dungeons() -> list[dict]:
    result = []
    for d in DUNGEONS:
        rec = REALMS[min(d["recommended_realm"], len(REALMS) - 1)]
        result.append(
            {
                "code": d["code"],
                "name": d["name"],
                "recommended_realm_name": f"Cấp {rec['level']} · {rec['name']}",
                "stamina_cost": d["stamina_cost"],
                "desc": d["desc"],
            }
        )
    return result


def explore_dungeon(db: Session, player: Player, dungeon_code: str) -> dict:
    dungeon = next((d for d in DUNGEONS if d["code"] == dungeon_code), None)
    if not dungeon:
        return {"error": "Bí cảnh không tồn tại."}

    if player.stamina < dungeon["stamina_cost"]:
        return {"error": f"Thể lực không đủ (cần {dungeon['stamina_cost']}, hiện có {player.stamina}). Hãy Điều Tức trước."}

    if player.hp <= 1:
        return {"error": "Sinh lực quá thấp, hãy Điều Tức hoặc dùng Hồi Xuân Đan trước khi vào Bí Cảnh."}

    player.stamina -= dungeon["stamina_cost"]
    monster = random.choice(dungeon["monsters"])
    eff = compute_effective_stats(player)

    p_hp = min(player.hp, eff["effective_max_hp"])
    m_hp = monster["hp"]
    battle_rounds = []

    # Thần thức tăng tỉ lệ Bạo Kích!
    crit_chance = min(0.55, 0.18 + (player.than_thuc or 10) * 0.0015)

    for rnd in range(1, 21):
        crit = 1.6 if random.random() < crit_chance else 1.0
        p_dmg = max(1, int((eff["effective_atk"] - monster["defense"] * 0.55) * random.uniform(0.9, 1.15) * crit))
        m_hp -= p_dmg
        crit_txt = " (Bạo Kích!)" if crit > 1.0 else ""
        battle_rounds.append(f"Hiệp {rnd}: {player.dao_hieu} xuất chiêu gây {p_dmg:,} sát thương{crit_txt} lên {monster['name']}.")
        if m_hp <= 0:
            break

        m_dmg = max(1, int((monster["atk"] - eff["effective_def"] * 0.6) * random.uniform(0.88, 1.12)))
        p_hp -= m_dmg
        battle_rounds.append(f"Hiệp {rnd}: {monster['name']} phản kích gây {m_dmg:,} sát thương.")
        if p_hp <= 0:
            break

    victory = m_hp <= 0
    player.hp = max(1, p_hp)
    dropped_item_name = None

    if victory:
        player.wins += 1
        tu_vi_gain = monster["tu_vi"]
        linh_thach_gain = monster["linh_thach"]
        player.tu_vi = min(player.max_tu_vi, player.tu_vi + tu_vi_gain)
        player.linh_thach += linh_thach_gain

        if random.random() < 0.35 and monster.get("drop") in ITEMS:
            drop_code = monster["drop"]
            add_item_to_inventory(db, player, drop_code, 1)
            dropped_item_name = ITEMS[drop_code]["name"]

        # 65% tỉ lệ rơi Dược Liệu Luyện Đan phù hợp cấp Bí Cảnh!
        herb_note = ""
        if dungeon.get("herb_drops") and random.random() < 0.65:
            herb_code = random.choice(dungeon["herb_drops"])
            herb_qty = random.randint(1, 3)
            add_item_to_inventory(db, player, herb_code, herb_qty)
            herb_note = f", hái được [{ITEMS[herb_code]['name']} x{herb_qty}]"

        summary = (
            f"Tại {dungeon['name']}, đạo hữu đánh bại {monster['name']}! "
            f"Nhận +{tu_vi_gain:,} Tu Vi, +{linh_thach_gain:,} Linh Thạch"
            + (f", rơi [{dropped_item_name}]" if dropped_item_name else "")
            + herb_note
            + "."
        )
    else:
        player.losses += 1
        summary = f"Tại {dungeon['name']}, đạo hữu thất thủ trước {monster['name']} và phải độn thổ rút lui."

    # Cập nhật số trận Buff Lực Chiến tạm thời / Suy Yếu (tác dụng phụ)
    status_note = ""
    if (player.temp_buff_battles or 0) > 0:
        player.temp_buff_battles -= 1
        if player.temp_buff_battles <= 0:
            player.temp_atk_pct = 0
            if (player.debuff_battles or 0) > 0:
                status_note = f" (Hết dược lực Cuồng Bạo — rơi vào trạng thái Suy Yếu -{player.debuff_pct}% Công/Thủ trong {player.debuff_battles} trận!)"
    elif (player.debuff_battles or 0) > 0:
        player.debuff_battles -= 1
        if player.debuff_battles <= 0:
            player.debuff_pct = 0
            status_note = " (Trạng thái Suy Yếu đã tan biến!)"

    summary = summary + status_note
    add_log(db, player, "chien_dau", summary)
    db.commit()
    db.refresh(player)

    return {
        "victory": victory,
        "dungeon_name": dungeon["name"],
        "monster_name": monster["name"],
        "summary": summary,
        "rounds": battle_rounds,
        "dropped_item": dropped_item_name,
    }
