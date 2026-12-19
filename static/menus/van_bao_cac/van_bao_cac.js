// Cành Frontend: Menu Vạn Bảo Các (Thanh lọc gọn + Tìm kiếm nhanh)
(() => {
  let cachedItems = null;
  let activeFilter = "nguyen_lieu";
  let searchQ = "";

  async function buyItem(code) {
    try {
      const data = await window.GameAPI.request("/van-bao-cac/buy", {
        method: "POST",
        body: JSON.stringify({ item_code: code }),
      });
      window.GameCore.updatePlayer(data.player);
      window.GameCore.prependLog("vat_pham", data.result.message);
      window.GameCore.showToast(data.result.message);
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
      { key: "nguyen_lieu", label: "🌿 Dược Liệu" },
      { key: "lo_luyen", label: "🔥 Lò Luyện" },
      { key: "dan_duoc", label: "💊 Đan Dược" },
      { key: "phap_bao", label: "⚔️ Pháp Bảo" },
      { key: "cong_phap", label: "📖 Công Pháp" },
      { key: "all", label: "Tất Cả" },
    ];

    let list = activeFilter === "all" ? cachedItems : cachedItems.filter((i) => i.type === activeFilter);
    if (searchQ.trim()) {
      const kw = searchQ.trim().toLowerCase();
      list = list.filter((i) => i.name.toLowerCase().includes(kw) || i.desc.toLowerCase().includes(kw));
    }

    container.innerHTML = `
      <div class="smart-toolbar">
        <div class="seg-toggle" style="flex-wrap:wrap;">
          ${filters
            .map(
              (f) =>
                `<button class="seg-btn vbc-filter ${activeFilter === f.key ? "active" : ""}" data-filter="${f.key}">${f.label}</button>`
            )
            .join("")}
        </div>
        <input id="vbcSearch" class="smart-search" type="text" placeholder="🔍 Tìm hàng..." value="${searchQ}" />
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
    const sInp = document.getElementById("vbcSearch");
    if (sInp) {
      sInp.oninput = (e) => {
        searchQ = e.target.value;
        const pos = e.target.selectionStart;
        render(container);
        const nextInp = document.getElementById("vbcSearch");
        if (nextInp) { nextInp.focus(); nextInp.setSelectionRange(pos, pos); }
      };
    }
    container.querySelectorAll(".vbc-buy").forEach((b) => {
      b.onclick = () => buyItem(b.dataset.code);
    });
  }

  window.GameCore.registerMenu("van_bao_cac", { render });
})();
