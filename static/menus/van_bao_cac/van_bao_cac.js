// Cành Frontend: Menu Vạn Bảo Các (Có bộ lọc Dược Liệu, Lò Luyện, Đan Dược, Pháp Bảo, Công Pháp)
(() => {
  let cachedItems = null;
  let activeFilter = "all";

  async function buyItem(code) {
    try {
      const data = await window.GameAPI.request("/van-bao-cac/buy", {
        method: "POST",
        body: JSON.stringify({ item_code: code }),
      });
      window.GameCore.updatePlayer(data.player);
      window.GameCore.showToast(data.result.message);
      window.GameCore.refreshLogs();
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  async function render(container) {
    if (!cachedItems) {
      const data = await window.GameAPI.request("/van-bao-cac/items");
      cachedItems = data.items;
    }

    const filters = [
      { key: "all", label: "Tất Cả" },
      { key: "nguyen_lieu", label: "🌿 Dược Liệu" },
      { key: "lo_luyen", label: "🔥 Lò Luyện Đan" },
      { key: "dan_duoc", label: "💊 Đan Dược" },
      { key: "phap_bao", label: "⚔️ Pháp Bảo" },
      { key: "cong_phap", label: "📖 Công Pháp" },
    ];

    const list = activeFilter === "all" ? cachedItems : cachedItems.filter((i) => i.type === activeFilter);

    container.innerHTML = `
      <h3>🏮 Vạn Bảo Các</h3>
      <p class="muted">Mua Dược Liệu luyện đan, Lò Luyện Đan, Đan Dược, Pháp Bảo và Công Pháp thượng thừa.</p>
      <div class="dp-subtabs">
        ${filters
          .map(
            (f) =>
              `<button class="dp-subtab vbc-filter ${activeFilter === f.key ? "active" : ""}" data-filter="${f.key}">${f.label}</button>`
          )
          .join("")}
      </div>
      <div class="card-grid">
        ${list
          .map(
            (item) => `
          <div class="item-card">
            <div>
              <div class="item-top">
                <span class="item-title">${item.name}</span>
                <span class="rarity">${item.rarity}</span>
              </div>
              <p class="item-desc">${item.desc}</p>
            </div>
            <div class="item-footer">
              <span class="vbc-price">💎 ${item.price.toLocaleString()}</span>
              <button class="btn btn-gold btn-sm vbc-buy" data-code="${item.code}">Mua</button>
            </div>
          </div>`
          )
          .join("")}
      </div>
    `;

    container.querySelectorAll(".vbc-filter").forEach((b) => {
      b.onclick = () => {
        activeFilter = b.dataset.filter;
        render(container);
      };
    });
    container.querySelectorAll(".vbc-buy").forEach((b) => {
      b.onclick = () => buyItem(b.dataset.code);
    });
  }

  window.GameCore.registerMenu("van_bao_cac", { render });
})();
