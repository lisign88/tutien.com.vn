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

    # Tải Võ Học, Pháp Thuật (Kim Đan+) và Thần Thông đang kích hoạt
    from backend.menus.dong_phu.luyen_vo import MARTIAL_CATALOG, load_martial_data, save_martial_data

    m_data = load_martial_data(player)
    m_active = m_data["active"]
    m_learned = m_data["learned"]
    used_than_thong = False
    tt_cd = int(m_data.get("than_thong_cd", 0))

    vh_code = m_active.get("vo_hoc", "")
    pt_code = m_active.get("phap_thuat", "")
    tt_code = m_active.get("than_thong", "")

    # Tính tổng Phòng Thủ (giảm sát thương + phản đòn), Thân Pháp (né tránh), và Bảo Mệnh (cứu mạng 1 lần/trận!)
    dmg_reduce_pct = 0
    reflect_pct = 0
    dodge_pct = 0
    revive_source = None  # (name, revive_hp_pct, counter_dmg_pct, is_than_thong, cooldown)
    revived_once = False

    def _collect_passive(code: str, is_tt: bool = False):
        nonlocal dmg_reduce_pct, reflect_pct, dodge_pct, revive_source
        if not code or code not in MARTIAL_CATALOG or code not in m_learned:
            return
        meta = MARTIAL_CATALOG[code]
        if player.realm_index < meta["min_realm"]:
            return
        if is_tt and tt_cd > 0:
            return
        lvl = max(1, int(m_learned[code].get("level", 1)))
        bonus = (lvl - 1) * 3 if meta["mtype"] == "vo_hoc" else 0
        dmg_reduce_pct = min(90, dmg_reduce_pct + meta.get("dmg_reduce_pct", 0) + bonus)
        reflect_pct = min(80, reflect_pct + meta.get("reflect_pct", 0))
        dodge_pct = min(80, dodge_pct + meta.get("dodge_pct", 0) + bonus)
        if meta.get("revive_hp_pct"):
            revive_source = (
                meta["name"],
                meta["revive_hp_pct"],
                meta.get("skill_dmg_pct", 0),
                is_tt,
                meta.get("cooldown", 4),
            )

    _collect_passive(vh_code)
    if player.realm_index >= 2:
        _collect_passive(pt_code)
    if tt_code in MARTIAL_CATALOG and MARTIAL_CATALOG[tt_code].get("role") in ("phong_thu", "than_phap", "bao_menh"):
        _collect_passive(tt_code, is_tt=True)

    for rnd in range(1, 21):
        crit = 1.6 if random.random() < crit_chance else 1.0
        base_dmg = max(1, int((eff["effective_atk"] - monster["defense"] * 0.55) * random.uniform(0.9, 1.15) * crit))
        skill_label = ""

        # 1. Thần Thông tấn công / thân pháp / phòng thủ (kích hoạt hiệp 2 nếu hết hồi chiêu)
        if not used_than_thong and tt_cd <= 0 and rnd == 2 and tt_code in MARTIAL_CATALOG and tt_code in m_learned:
            tt_meta = MARTIAL_CATALOG[tt_code]
            if player.realm_index >= tt_meta["min_realm"] and tt_meta.get("role") != "bao_menh":
                tt_prof = int(m_learned[tt_code].get("proficiency", 0))
                if tt_meta.get("skill_dmg_pct"):
                    tt_mult = (tt_meta["skill_dmg_pct"] / 100.0) * (1 + tt_prof / 200.0)
                    base_dmg = max(1, int(eff["effective_atk"] * tt_mult))
                if tt_meta.get("heal_pct"):
                    heal_amt = int(eff["effective_max_hp"] * tt_meta["heal_pct"] / 100)
                    p_hp = min(eff["effective_max_hp"], p_hp + heal_amt)
                used_than_thong = True
                m_data["than_thong_cd"] = tt_meta.get("cooldown", 4)
                skill_label = f" ⚡ Thần Thông [{tt_meta['name']}]"
        # 2. Pháp Thuật tấn công (từ Kim Đan+)
        elif player.realm_index >= 2 and pt_code in MARTIAL_CATALOG and pt_code in m_learned and MARTIAL_CATALOG[pt_code].get("skill_dmg_pct"):
            pt_meta = MARTIAL_CATALOG[pt_code]
            if random.randint(1, 100) <= pt_meta.get("proc_rate", 45):
                pt_prof = int(m_learned[pt_code].get("proficiency", 0))
                pt_mult = (pt_meta["skill_dmg_pct"] / 100.0) * (1 + pt_prof / 180.0)
                base_dmg = max(1, int(base_dmg * pt_mult))
                skill_label = f" 🔮 Pháp Thuật [{pt_meta['name']}]"
        # 3. Võ Học tấn công (vô hạn tầng Võ Ý!)
        elif vh_code in MARTIAL_CATALOG and vh_code in m_learned and MARTIAL_CATALOG[vh_code].get("skill_dmg_pct") and random.random() < 0.45:
            vh_meta = MARTIAL_CATALOG[vh_code]
            vh_lvl = max(1, int(m_learned[vh_code].get("level", 1)))
            vh_mult = (vh_meta["skill_dmg_pct"] / 100.0) * (1 + (vh_lvl - 1) * 0.15)
            base_dmg = max(1, int(base_dmg * vh_mult))
            skill_label = f" 🥋 [{vh_meta['name']} T{vh_lvl}]"

        m_hp -= base_dmg
        crit_txt = " (Bạo Kích!)" if crit > 1.0 else ""
        battle_rounds.append(f"Hiệp {rnd}: {player.dao_hieu}{skill_label} gây {base_dmg:,} sát thương{crit_txt} lên {monster['name']}.")
        if m_hp <= 0:
            break

        # Yêu thú phản kích: kiểm tra Thân Pháp (Né Tránh) & Phòng Thủ (Giảm + Phản sát thương)!
        if dodge_pct > 0 and random.randint(1, 100) <= dodge_pct:
            battle_rounds.append(f"Hiệp {rnd}: 💨 Thân pháp linh hoạt! {player.dao_hieu} né tránh hoàn toàn đòn đánh của {monster['name']}.")
            continue

        raw_m_dmg = max(1, int((monster["atk"] - eff["effective_def"] * 0.6) * random.uniform(0.88, 1.12)))
        m_dmg = max(1, int(raw_m_dmg * (1 - dmg_reduce_pct / 100.0)))
        p_hp -= m_dmg
        def_txt = f" (Phòng Thủ giảm {dmg_reduce_pct}%)" if dmg_reduce_pct > 0 else ""
        battle_rounds.append(f"Hiệp {rnd}: {monster['name']} phản kích gây {m_dmg:,} sát thương{def_txt}.")

        if reflect_pct > 0:
            ref_dmg = max(1, int(raw_m_dmg * reflect_pct / 100.0))
            m_hp -= ref_dmg
            battle_rounds.append(f"Hiệp {rnd}: 🛡️ Hộ thể phản chấn gây {ref_dmg:,} sát thương ngược lại {monster['name']}!")
            if m_hp <= 0:
                break

        # Bảo Mệnh: khi sắp chết tự động giữ mạng & hồi HP!
        if p_hp <= 0 and not revived_once and revive_source:
            r_name, r_hp_pct, r_cnt_pct, r_is_tt, r_cd = revive_source
            revived_once = True
            p_hp = max(1, int(eff["effective_max_hp"] * r_hp_pct / 100.0))
            if r_is_tt:
                used_than_thong = True
                m_data["than_thong_cd"] = r_cd
            counter_txt = ""
            if r_cnt_pct > 0:
                c_dmg = max(1, int(eff["effective_atk"] * r_cnt_pct / 100.0))
                m_hp -= c_dmg
                counter_txt = f" & phản kích {c_dmg:,} sát thương!"
            battle_rounds.append(f"Hiệp {rnd}: 💎 BẢO MỆNH [{r_name}] kích hoạt! Thoát chết trong gang tấc, hồi {p_hp:,} HP{counter_txt}")
            if m_hp <= 0:
                break

        if p_hp <= 0:
            break

    if not used_than_thong and tt_cd > 0:
        m_data["than_thong_cd"] = tt_cd - 1
    save_martial_data(player, m_data)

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

        # 22% tỉ lệ đoạt được Bí Kíp Công Pháp / Võ Học / Pháp Thuật từ yêu thú!
        book_note = ""
        if random.random() < 0.22:
            drop_pool = [
                c for c, m in MARTIAL_CATALOG.items()
                if c not in m_data["learned"]
                and m["source"] in ("shop_or_drop", "drop_or_comprehend")
                and player.realm_index >= max(0, m["min_realm"] - 1)
            ]
            if drop_pool:
                got_code = random.choice(drop_pool)
                m_data["learned"][got_code] = {"proficiency": 0, "level": 1}
                save_martial_data(player, m_data)
                book_note = f", đoạt được bí kíp [{MARTIAL_CATALOG[got_code]['name']}]!"

        summary = (
            f"Tại {dungeon['name']}, đạo hữu đánh bại {monster['name']}! "
            f"Nhận +{tu_vi_gain:,} Tu Vi, +{linh_thach_gain:,} Linh Thạch"
            + (f", rơi [{dropped_item_name}]" if dropped_item_name else "")
            + herb_note
            + book_note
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
