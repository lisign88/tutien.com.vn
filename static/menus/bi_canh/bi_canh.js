// Cành Frontend: Menu Bí Cảnh (Đánh Yêu Thú)
(() => {
  let cachedDungeons = null;

  async function explore(code) {
    try {
      const data = await window.GameAPI.request("/bi-canh/explore", {
        method: "POST",
        body: JSON.stringify({ dungeon_code: code }),
      });
      window.GameCore.updatePlayer(data.player);
      const box = document.getElementById("bcBattleBox");
      if (box) {
        box.classList.remove("hidden");
        const cls = data.result.victory ? "battle-win" : "battle-lose";
        box.innerHTML = `
          <div class="${cls}">${data.result.summary}</div>
          ${data.result.rounds.map((r) => `<div>• ${r}</div>`).join("")}
        `;
      }
      window.GameCore.showToast(data.result.victory ? "⚔️ Chiến thắng yêu thú!" : "🩸 Thất thủ rút lui!");
      window.GameCore.refreshLogs();
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  async function render(container) {
    if (!cachedDungeons) {
      const data = await window.GameAPI.request("/bi-canh/list");
      cachedDungeons = data.dungeons;
    }

    container.innerHTML = `
      <h3>Bí Cảnh Lịch Luyện</h3>
      <p class="muted">Tiêu hao Thể Lực để khiêu chiến Yêu Thú, nhận Tu Vi, Linh Thạch và cơ hội rơi Pháp Bảo / Đan Dược.</p>
      <div class="card-grid">
        ${cachedDungeons
          .map(
            (d) => `
          <div class="item-card">
            <div>
              <div class="item-top">
                <span class="item-title">${d.name}</span>
                <span class="rarity">${d.recommended_realm_name}+</span>
              </div>
              <p class="item-desc">${d.desc}</p>
            </div>
            <div class="item-footer">
              <small class="muted" style="margin:0">⚡ ${d.stamina_cost} Thể lực</small>
              <button class="btn btn-gold btn-sm bc-fight-btn" data-code="${d.code}">Khiêu Chiến</button>
            </div>
          </div>`
          )
          .join("")}
      </div>
      <div id="bcBattleBox" class="battle-box hidden"></div>
    `;

    container.querySelectorAll(".bc-fight-btn").forEach((btn) => {
      btn.onclick = () => explore(btn.dataset.code);
    });
  }

  window.GameCore.registerMenu("bi_canh", { render });
})();
