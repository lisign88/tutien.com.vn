// Cành Frontend: Menu Cá Nhân (Xem Trang Bị & Thông Số Cá Nhân)
(() => {
  let mountEl = null;

  async function unequipItem(id) {
    try {
      const data = await window.GameAPI.request("/tui-do/equip", {
        method: "POST",
        body: JSON.stringify({ inventory_id: id }),
      });
      window.GameCore.updatePlayer(data.player);
      window.GameCore.showToast(data.result.message);
      window.GameCore.refreshLogs();
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  function renderEquipSlot(title, icon, item) {
    if (!item) {
      return `
        <div class="cn-equip-slot">
          <div>
            <div class="cn-slot-label">${icon} ${title}</div>
            <div class="cn-slot-empty" style="margin-top:8px;">Chưa trang bị</div>
          </div>
          <div>
            <button class="btn btn-ghost btn-sm cn-open-bag">Mở Túi Càn Khôn</button>
          </div>
        </div>
      `;
    }
    return `
      <div class="cn-equip-slot filled">
        <div>
          <div class="item-top">
            <span class="cn-slot-label">${icon} ${title}</span>
            <span class="rarity">${item.rarity}</span>
          </div>
          <div class="item-title" style="margin-top:6px;">${item.item_name}</div>
          <p class="item-desc" style="margin-top:4px;">${item.desc}</p>
        </div>
        <div class="item-footer">
          <span class="badge badge-ok">Đang sử dụng</span>
          <button class="btn btn-ghost btn-sm cn-unequip" data-id="${item.id}">Gỡ ra</button>
        </div>
      </div>
    `;
  }

  function render(container, player) {
    mountEl = container;
    if (!player) return;

    const inv = player.inventory || [];
    const equippedPhapBao = inv.find((i) => i.item_type === "phap_bao" && i.is_equipped);
    const equippedCongPhap = inv.find((i) => i.item_type === "cong_phap" && i.is_equipped);
    const equippedFurnace = inv.find((i) => i.item_type === "lo_luyen" && i.is_equipped);

    const elemHtml = (player.elements || [])
      .map((e) => `<span class="elem-pill" style="color:${e.color}">${e.name}</span>`)
      .join("");

    container.innerHTML = `
      <h3>👤 Hồ Sơ Cá Nhân</h3>
      <p class="muted">Xem toàn bộ thông số chiến đấu, tư chất, nền móng cảnh giới và trang bị đang sử dụng.</p>

      <div class="cn-grid">
        <div class="cn-box">
          <h4>☯ Thông Tin Tu Sĩ</h4>
          <div class="cn-row"><span>Đạo Hiệu</span><strong class="text-gold">${player.dao_hieu}</strong></div>
          <div class="cn-row"><span>Tài Khoản</span><strong>${player.username}</strong></div>
          <div class="cn-row"><span>Cảnh Giới</span><strong class="text-gold">${player.realm_display}</strong></div>
          <div class="cn-row"><span>Tông Môn</span><strong style="color:var(--jade)">${player.sect_name}</strong></div>
          <div class="cn-row"><span>Tư Chất</span><strong style="color:${player.aptitude_color}">${player.aptitude_name}</strong></div>
          <div class="cn-row"><span>Nguyên Tố</span><div class="elem-pills">${elemHtml}</div></div>
          <div class="cn-row"><span>Tốc Độ Tu Luyện</span><strong style="color:var(--jade)">x${player.cultivation_multiplier}</strong></div>
          <div class="cn-row"><span>Nghề Luyện Đan</span><strong class="text-gold">🔥 ${player.alchemy_title || "Phụ Trợ · 1 Tinh"}</strong></div>
        </div>

        <div class="cn-box">
          <h4>⚔️ Thông Số Chiến Đấu & Nền Móng</h4>
          <div class="cn-row"><span>Tu Vi</span><strong>${player.tu_vi.toLocaleString()} / ${player.max_tu_vi.toLocaleString()}</strong></div>
          <div class="cn-row"><span>Sinh Lực (HP)</span><strong>${player.hp.toLocaleString()} / ${player.max_hp.toLocaleString()}</strong></div>
          <div class="cn-row"><span>Thể Lực</span><strong>${player.stamina} / ${player.max_stamina}</strong></div>
          <div class="cn-row"><span>Công Kích (ATK)</span><strong>${player.atk.toLocaleString()}</strong></div>
          <div class="cn-row"><span>Phòng Thủ (DEF)</span><strong>${player.defense.toLocaleString()}</strong></div>
          <div class="cn-row"><span>👁️ Thần Thức</span><strong style="color:#c084fc">${player.than_thuc || 10}</strong></div>
          <div class="cn-row"><span>Linh Thạch</span><strong class="text-gold">💎 ${player.linh_thach.toLocaleString()}</strong></div>
          <div class="cn-row"><span>Chiến Tích</span><strong>${player.wins} Thắng · ${player.losses} Bại</strong></div>
          ${
            (player.enlightenment_turns || 0) > 0
              ? `<div class="cn-row"><span>🧠 Ngộ Đạo</span><strong style="color:var(--jade)">x${(player.enlightenment_mult / 100).toFixed(0)} Tu Vi (${player.enlightenment_turns} lượt)</strong></div>`
              : ""
          }
          ${
            (player.temp_buff_battles || 0) > 0
              ? `<div class="cn-row"><span>🔥 Cuồng Bạo</span><strong class="text-gold">+${player.temp_atk_pct}% Công (${player.temp_buff_battles} trận)</strong></div>`
              : (player.debuff_battles || 0) > 0
              ? `<div class="cn-row"><span>🩸 Suy Yếu</span><strong style="color:#ff8a80">-${player.debuff_pct}% Công/Thủ (${player.debuff_battles} trận)</strong></div>`
              : ""
          }
          <div class="cn-row">
            <span>Nền Móng Cực Cảnh</span>
            <strong>
              Luyện Thể T${player.luyen_the_peak || (player.realm_index === 0 ? player.realm_stage : 9)} ·
              Trúc Cơ T${player.truc_co_peak || (player.realm_index === 1 ? player.realm_stage : 0)} ·
              Kim Đan T${player.kim_dan_peak || (player.realm_index === 2 ? player.realm_stage : 0)}
            </strong>
          </div>
        </div>
      </div>

      <div class="cn-box" style="margin-bottom:14px;">
        <h4>🛡️ Trang Bị Đang Sử Dụng</h4>
        <div class="cn-equip-grid">
          ${renderEquipSlot("Pháp Bảo", "⚔️", equippedPhapBao)}
          ${renderEquipSlot("Công Pháp (Bí Kíp)", "📖", equippedCongPhap)}
          ${renderEquipSlot("Lò Luyện Đan", "🔥", equippedFurnace)}
        </div>
      </div>

      <div class="cn-box">
        <h4>🥋 Công Pháp · Võ Học · Pháp Thuật · Thần Thông Đang Vận Hành ${
          player.martial_active?.has_synergy ? `<span class="badge badge-ok" style="margin-left:6px;">✨ Song Tu Thể-Khí</span>` : ""
        }</h4>
        <div class="cn-row"><span>📖 Công Pháp Luyện Khí</span><strong class="text-gold">${player.martial_active?.cong_phap_khi || "Chưa kích hoạt"}</strong></div>
        <div class="cn-row"><span>🛡️ Công Pháp Luyện Thể</span><strong class="text-gold">${player.martial_active?.cong_phap_the || "Chưa kích hoạt"}</strong></div>
        <div class="cn-row"><span>🥋 Võ Học</span><strong class="text-gold">${player.martial_active?.vo_hoc || "Chưa kích hoạt"}</strong></div>
        <div class="cn-row"><span>🔮 Pháp Thuật (Kim Đan+)</span><strong class="text-gold">${player.martial_active?.phap_thuat || "Chưa kích hoạt"}</strong></div>
        <div class="cn-row"><span>⚡ Thần Thông</span><strong style="color:#c084fc">${player.martial_active?.than_thong || "Chưa kích hoạt"}</strong></div>
      </div>
    `;

    container.querySelectorAll(".cn-unequip").forEach((b) => {
      b.onclick = () => unequipItem(Number(b.dataset.id));
    });
    container.querySelectorAll(".cn-open-bag").forEach((b) => {
      b.onclick = () => {
        if (window.MenuDongPhu && window.MenuDongPhu.openSubTab) {
          window.MenuDongPhu.openSubTab("tui_do");
        }
        window.GameCore.switchMenu("dong_phu");
      };
    });
  }

  window.GameCore.registerMenu("ca_nhan", {
    render,
    onPlayerUpdate: (p) => { if (mountEl) render(mountEl, p); },
  });
})();
