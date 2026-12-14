"""Cành Backend: Menu Động Phủ (Tu Luyện, Điều Tức, Đột Phá 30 Cảnh Giới)."""

import random
from sqlalchemy.orm import Session

from backend.core.models import Player
from backend.core.player_service import add_log, compute_effective_stats
from backend.core.world_data import (
    REALMS,
    calc_max_tu_vi,
    get_allowed_max_stage,
    get_realm_display,
)


def cultivate(db: Session, player: Player) -> dict:
    if player.realm_index >= len(REALMS):
        return {"event": "max_realm", "tu_vi_gained": 0, "message": "Đạo hữu đã chứng đạo Đạo Tổ Vĩnh Hằng!"}

    eff = compute_effective_stats(player)
    realm = REALMS[player.realm_index]
    stage = max(1, player.realm_stage)

    # Tốc độ tăng tu vi tỉ lệ thuận với cảnh giới hiện tại để trải nghiệm 30 cấp mượt mà
    base_gain = max(16, int(realm["base_tu_vi"] * 0.14)) + stage * 4
    raw_gain = int(base_gain * eff["cultivation_multiplier"] * random.uniform(0.88, 1.18))

    roll = random.random()
    extra_linh_thach = 0
    if roll < 0.15:
        raw_gain = int(raw_gain * 1.85)
        extra_linh_thach = random.randint(10, 24) * (player.realm_index + 1)
        player.linh_thach += extra_linh_thach
        event_type = "ky_ngo"
        msg = (
            f"Kỳ ngộ đốn ngộ! Nguyên tố trong cơ thể cộng hưởng thiên địa, nhận +{raw_gain:,} Tu Vi "
            f"và {extra_linh_thach:,} Linh Thạch."
        )
    elif roll > 0.94:
        raw_gain = max(5, raw_gain // 2)
        event_type = "tam_ma"
        msg = f"Tâm cảnh hơi dao động, chỉ hấp thu được +{raw_gain:,} Tu Vi."
    else:
        event_type = "binh_thuong"
        msg = f"Bế quan thổ nạp linh khí, Tu Vi tăng +{raw_gain:,}."

    # Tiêu hao 1 lượt Ngộ Đạo nếu đang có buff Ngộ Đạo
    enlight_note = ""
    if (player.enlightenment_turns or 0) > 0:
        player.enlightenment_turns -= 1
        enlight_note = f" [Ngộ Đạo x{(player.enlightenment_mult or 100)/100:.0f}, còn {player.enlightenment_turns} lượt]"
        if player.enlightenment_turns <= 0:
            player.enlightenment_mult = 100

    player.tu_vi = min(player.max_tu_vi, player.tu_vi + raw_gain)
    player.stamina = min(player.max_stamina, player.stamina + 3)
    player.hp = min(eff["effective_max_hp"], player.hp + max(5, eff["effective_max_hp"] // 25))

    msg = msg + enlight_note
    add_log(db, player, "tu_luyen", msg)
    db.commit()
    db.refresh(player)
    return {
        "event": event_type,
        "tu_vi_gained": raw_gain,
        "linh_thach_gained": extra_linh_thach,
        "message": msg,
    }


def breakthrough(db: Session, player: Player, advance_major: bool = False) -> dict:
    """
    Đột phá cảnh giới:
    - Nếu còn tầng nhỏ hơn trần cho phép (allowed_max_stage):
      + Mặc định (advance_major=False): lên tầng tiếp theo (vd Luyện Thể 9 -> 10 Cực Cảnh, Trúc Cơ 9 -> 10/11/12).
      + Nếu advance_major=True và đã đạt >= min_break_stage (tầng 9): cho phép bỏ qua cực cảnh để lên thẳng Đại Cảnh Giới kế tiếp.
    - Nếu đã chạm trần tầng cho phép: đột phá lên Đại Cảnh Giới kế tiếp!
    """
    if player.realm_index >= len(REALMS):
        return {"success": False, "message": "Đạo hữu đã đạt đỉnh cao Đạo Tổ Vĩnh Hằng!"}

    if player.tu_vi < player.max_tu_vi:
        return {"success": False, "message": "Tu Vi chưa viên mãn, không thể cưỡng ép đột phá!"}

    realm = REALMS[player.realm_index]
    stage = max(1, player.realm_stage)
    apt_code = player.aptitude_code or "ha"
    allowed_max = get_allowed_max_stage(player.realm_index, apt_code, player.truc_co_peak or 0)

    will_advance_major = (stage >= allowed_max) or (advance_major and stage >= realm["min_break_stage"])

    base_rate = realm["breakthrough_rate"]
    if not will_advance_major:
        base_rate = min(98, base_rate + 8)
    final_rate = min(99, base_rate + player.breakthrough_bonus)
    player.breakthrough_bonus = 0

    success = random.randint(1, 100) <= final_rate
    if success:
        if will_advance_major:
            # Lưu lại đỉnh cao tầng Luyện Thể / Trúc Cơ / Kim Đan trước khi lên Đại Cảnh Giới!
            if realm["mode"] == "luyen_the":
                player.luyen_the_peak = max(player.luyen_the_peak or 0, stage)
            elif realm["mode"] == "truc_co":
                player.truc_co_peak = max(player.truc_co_peak or 0, stage)
            elif realm["mode"] == "kim_dan":
                player.kim_dan_peak = max(player.kim_dan_peak or 0, stage)

            # Thưởng nền móng cực cảnh (tầng 10/11/12 cho thưởng chỉ số vượt trội!)
            extreme_mult = 1.0
            if realm["mode"] in ("luyen_the", "truc_co", "kim_dan") and stage >= 10:
                extreme_mult = {10: 1.4, 11: 1.85, 12: 2.5}.get(stage, 1.0)

            hp_up = int(realm["hp_gain"] * 2 * extreme_mult)
            atk_up = int(realm["atk_gain"] * 2 * extreme_mult)
            def_up = int(realm["def_gain"] * 2 * extreme_mult)

            player.realm_index += 1
            player.realm_stage = 1
        else:
            next_stage = stage + 1
            # Nếu đột phá vào Tầng 10 / 11 / 12 (Cực/Thiên/Tiên Cảnh) thưởng mạnh hơn!
            stage_mult = {10: 1.6, 11: 2.2, 12: 3.2}.get(next_stage, 1.0)
            hp_up = int(realm["hp_gain"] * stage_mult)
            atk_up = int(realm["atk_gain"] * stage_mult)
            def_up = int(realm["def_gain"] * stage_mult)
            player.realm_stage = next_stage

            if realm["mode"] == "luyen_the":
                player.luyen_the_peak = max(player.luyen_the_peak or 0, next_stage)
            elif realm["mode"] == "truc_co":
                player.truc_co_peak = max(player.truc_co_peak or 0, next_stage)
            elif realm["mode"] == "kim_dan":
                player.kim_dan_peak = max(player.kim_dan_peak or 0, next_stage)

        player.max_hp += hp_up
        player.atk += atk_up
        player.defense += def_up
        player.hp = compute_effective_stats(player)["effective_max_hp"]
        player.stamina = player.max_stamina
        player.tu_vi = 0
        player.max_tu_vi = calc_max_tu_vi(player.realm_index, player.realm_stage)

        new_realm_name = get_realm_display(player.realm_index, player.realm_stage)
        if will_advance_major:
            msg = f"Vượt Thiên Kiếp thành công! Tấn thăng đại cảnh giới: {new_realm_name} (+{hp_up:,} HP, +{atk_up:,} Công, +{def_up:,} Thủ)."
        else:
            msg = f"Đột phá thành công! Bước vào {new_realm_name} (+{hp_up:,} HP, +{atk_up:,} Công, +{def_up:,} Thủ)."

        add_log(db, player, "dot_pha", msg)
        db.commit()
        db.refresh(player)
        return {"success": True, "is_major": will_advance_major, "new_realm": new_realm_name, "message": msg}

    # Thất bại
    tu_vi_loss = int(player.max_tu_vi * 0.25)
    hp_loss = max(10, int(player.hp * 0.30))
    player.tu_vi = max(0, player.tu_vi - tu_vi_loss)
    player.hp = max(1, player.hp - hp_loss)
    msg = (
        f"Đột phá thất bại (Tỉ lệ {final_rate}%)! Kinh mạch chấn động, "
        f"tổn thất {tu_vi_loss:,} Tu Vi và {hp_loss:,} Sinh Lực."
    )
    add_log(db, player, "dot_pha", msg)
    db.commit()
    db.refresh(player)
    return {"success": False, "is_major": will_advance_major, "message": msg}


def meditate(db: Session, player: Player) -> dict:
    eff = compute_effective_stats(player)
    player.hp = eff["effective_max_hp"]
    player.stamina = player.max_stamina
    msg = "Tĩnh tâm điều tức, hồi phục hoàn toàn Sinh Lực và Thể Lực."
    add_log(db, player, "tu_luyen", msg)
    db.commit()
    db.refresh(player)
    return {"message": msg}
