// Cành Frontend: Menu Thiên Đạo Đồ Giám (10 Nguyên Tố, 6 Tư Chất, 30 Cảnh Giới)
(() => {
  let codex = null;

  async function render(container, player) {
    if (!codex) {
      codex = await window.GameAPI.request("/world/codex");
    }

    const groupLabel = { ngu_hanh: "Ngũ Hành", hiem: "Biến Dị Hiếm", vo: "Nghìn Năm Có Một" };

    container.innerHTML = `
      <h3>📖 Thiên Đạo Đồ Giám</h3>
      <p class="muted">Tra cứu toàn bộ 10 Nguyên Tố, 6 Bậc Tư Chất và 30 Cấp Cảnh Giới Tu Tiên.</p>

      <div class="dg-section">
        <h4>1. 10 Nguyên Tố (Tất cả tùy duyên)</h4>
        <div class="dg-elem-grid">
          ${codex.elements
            .map(
              (e) => `
            <div class="dg-elem-card">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
                <b style="color:${e.color}">${e.label}</b>
                <span class="rarity">${groupLabel[e.group] || ""}</span>
              </div>
              <div style="font-size:12px;color:var(--muted);line-height:1.4">${e.desc}</div>
            </div>`
            )
            .join("")}
        </div>
      </div>

      <div class="dg-section">
        <h4>2. 6 Bậc Tư Chất (Hạ → Trung → Thượng → Cực → Thiên → Tiên)</h4>
        <div class="dg-elem-grid">
          ${codex.aptitudes
            .map(
              (a) => `
            <div class="dg-elem-card">
              <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                <b style="color:${a.color}">${a.title}</b>
                <span class="rarity">${a.speed_bonus}%</span>
              </div>
              <div style="font-size:12px;color:var(--muted);line-height:1.4">${a.desc}</div>
            </div>`
            )
            .join("")}
        </div>
      </div>

      <div class="dg-section">
        <h4>3. 30 Cấp Cảnh Giới Tu Tiên</h4>
        <div class="dg-realm-grid">
          ${codex.realms
            .map((r) => {
              const isCur = player && player.realm_index + 1 === r.level;
              let stageDesc = "4 giai đoạn (Sơ · Trung · Thượng · Viên Mãn)";
              if (r.mode === "luyen_the") stageDesc = "10 tầng (Tầng 10 = Cực Cảnh)";
              if (r.mode === "truc_co") stageDesc = "12 tầng (10 Cực · 11 Thiên · 12 Tiên)";
              if (r.mode === "kim_dan") stageDesc = "12 tầng (Khóa theo đỉnh Trúc Cơ)";
              return `
              <div class="dg-realm-card ${isCur ? "current" : ""}">
                <div><b class="text-gold">Cấp ${r.level}. ${r.name}</b> (${r.seal})</div>
                <div style="color:var(--muted);font-size:11.5px;margin-top:3px">${stageDesc}</div>
              </div>`;
            })
            .join("")}
        </div>
      </div>
    `;
  }

  window.GameCore.registerMenu("do_giam", { render });
})();
