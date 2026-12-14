// Cành Frontend: Menu Túi Càn Khôn (Hỗ trợ Đan Dược theo Phẩm Chất, Lò Luyện, Pháp Bảo, Công Pháp, Dược Liệu)
(() => {
  let mountEl = null;

  async function useItem(id) {
    try {
      const data = await window.GameAPI.request("/tui-do/use", {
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

  async function equipItem(id) {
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

  function render(container, player) {
    mountEl = container;
    const inv = player?.inventory || [];
    container.innerHTML = `
      <h3>🎒 Túi Càn Khôn</h3>
      <p class="muted">Đan Dược phục dụng trực tiếp; Pháp Bảo, Công Pháp và Lò Luyện Đan chọn Trang Bị; Dược Liệu dùng trong Đan Phòng.</p>
      ${
        inv.length === 0
          ? `<div class="tui-do-empty">Túi Càn Khôn đang trống. Hãy ghé Vạn Bảo Các hoặc đánh Yêu Thú tại Bí Cảnh.</div>`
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
                      <small class="muted" style="margin:0">Số lượng: <b>${item.quantity}</b></small>
                      ${btn}
                    </div>
                  </div>`;
                })
                .join("")}
            </div>`
      }
    `;

    container.querySelectorAll(".td-use").forEach((b) => { b.onclick = () => useItem(Number(b.dataset.id)); });
    container.querySelectorAll(".td-equip").forEach((b) => { b.onclick = () => equipItem(Number(b.dataset.id)); });
  }

  window.MenuTuiDo = { render };

  window.GameCore.registerMenu("tui_do", {
    render,
    onPlayerUpdate: (p) => { if (mountEl) render(mountEl, p); },
  });
})();
