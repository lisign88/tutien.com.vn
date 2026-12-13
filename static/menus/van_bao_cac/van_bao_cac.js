// Cành Frontend: Menu Vạn Bảo Các (Cửa Hàng)
(() => {
  let cachedItems = null;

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

    container.innerHTML = `
      <h3>Vạn Bảo Các</h3>
      <p class="muted">Dùng Linh Thạch mua Đan Dược, Pháp Bảo và Công Pháp thượng thừa.</p>
      <div class="card-grid">
        ${cachedItems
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

    container.querySelectorAll(".vbc-buy").forEach((b) => {
      b.onclick = () => buyItem(b.dataset.code);
    });
  }

  window.GameCore.registerMenu("van_bao_cac", { render });
})();
