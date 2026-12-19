// Cành Frontend: Menu Túi Càn Khôn (Phân loại thông minh + Tìm kiếm)
(() => {
  let mountEl = null;
  let activeTab = "all";
  let searchQ = "";

  async function useItem(id) {
    try {
      const data = await window.GameAPI.request("/tui-do/use", {
        method: "POST",
        body: JSON.stringify({ inventory_id: id }),
      });
      window.GameCore.updatePlayer(data.player);
      window.GameCore.prependLog("vat_pham", data.result.message);
      window.GameCore.showToast(data.result.message);
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  async function equipItem(id) {
    try {
      const data = await window.GameAPI.request("/tui-do/equip", {
        method: "POST",
        body: JSON.stringify({ inventory_id: id }),
      });
      window.GameCore.updatePlayer(data.player);
      window.GameCore.prependLog("vat_pham", data.result.message);
      window.GameCore.showToast(data.result.message);
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  function render(container, player) {
    mountEl = container;
    const allInv = player?.inventory || [];
    const tabs = [
      { key: "all", label: `Tất Cả (${allInv.length})` },
      { key: "dan_duoc", label: "💊 Đan Dược" },
      { key: "nguyen_lieu", label: "🌿 Dược Liệu" },
      { key: "equip", label: "🛡️ Trang Bị & Lò" },
    ];

    let inv = allInv;
    if (activeTab === "equip") {
      inv = inv.filter((i) => ["phap_bao", "cong_phap", "lo_luyen"].includes(i.item_type));
    } else if (activeTab !== "all") {
      inv = inv.filter((i) => i.item_type === activeTab);
    }
    if (searchQ.trim()) {
      const kw = searchQ.trim().toLowerCase();
      inv = inv.filter((i) => i.item_name.toLowerCase().includes(kw) || i.desc.toLowerCase().includes(kw));
    }

    container.innerHTML = `
      <div class="smart-toolbar">
        <div class="seg-toggle">
          ${tabs
            .map((t) => `<button class="seg-btn td-tab ${activeTab === t.key ? "active" : ""}" data-tab="${t.key}">${t.label}</button>`)
            .join("")}
        </div>
        <input id="tdSearch" class="smart-search" type="text" placeholder="🔍 Tìm vật phẩm..." value="${searchQ}" />
      </div>
      ${
        inv.length === 0
          ? `<div class="tui-do-empty">Không có vật phẩm nào trong mục này.</div>`
          : `<div class="card-grid">
              ${inv
                .map((item) => {
                  let btn = `<span class="badge badge-muted">🌿 Nguyên Liệu</span>`;
                  if (item.item_type === "dan_duoc") {
                    btn = `<button class="btn btn-jade btn-sm td-use" data-id="${item.id}">Phục Dụng</button>`;
                  } else if (["phap_bao", "cong_phap", "lo_luyen"].includes(item.item_type)) {
                    btn = `<button class="btn ${item.is_equipped ? "btn-ghost" : "btn-gold"} btn-sm td-equip" data-id="${item.id}">${
                      item.is_equipped ? "Đang Đeo (Gỡ)" : "Trang Bị"
                    }</button>`;
                  }
                  const titleStyle = item.quality_color ? `style="color:${item.quality_color}"` : "";
                  return `
                  <div class="item-card ${item.is_equipped ? "equipped" : ""}">
                    <div>
                      <div class="item-top">
                        <span class="item-title" ${titleStyle}>${item.item_name}</span>
                        <span class="rarity">${item.rarity}</span>
                      </div>
                      <p class="item-desc">${item.desc}</p>
                    </div>
                    <div class="item-footer">
                      <small class="muted" style="margin:0">SL: <b>${item.quantity}</b></small>
                      ${btn}
                    </div>
                  </div>`;
                })
                .join("")}
            </div>`
      }
    `;

    container.querySelectorAll(".td-tab").forEach((b) => {
      b.onclick = () => { activeTab = b.dataset.tab; render(container, window.GameCore.getPlayer()); };
    });
    const sInp = document.getElementById("tdSearch");
    if (sInp) {
      sInp.oninput = (e) => {
        searchQ = e.target.value;
        const pos = e.target.selectionStart;
        render(container, window.GameCore.getPlayer());
        const nextInp = document.getElementById("tdSearch");
        if (nextInp) { nextInp.focus(); nextInp.setSelectionRange(pos, pos); }
      };
    }
    container.querySelectorAll(".td-use").forEach((b) => { b.onclick = () => useItem(Number(b.dataset.id)); });
    container.querySelectorAll(".td-equip").forEach((b) => { b.onclick = () => equipItem(Number(b.dataset.id)); });
  }

  window.MenuTuiDo = { render };

  window.GameCore.registerMenu("tui_do", {
    render,
    onPlayerUpdate: (p) => { if (mountEl) render(mountEl, p); },
  });
})();
