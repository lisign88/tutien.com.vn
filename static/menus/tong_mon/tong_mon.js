// Cành Frontend: Menu Tông Môn
(() => {
  let cachedSects = null;
  let mountEl = null;

  async function joinSect(code) {
    try {
      const data = await window.GameAPI.request("/tong-mon/join", {
        method: "POST",
        body: JSON.stringify({ sect_code: code }),
      });
      window.GameCore.updatePlayer(data.player);
      window.GameCore.showToast(data.result.message);
      window.GameCore.refreshLogs();
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  async function render(container, player) {
    mountEl = container;
    if (!cachedSects) {
      const data = await window.GameAPI.request("/tong-mon/list");
      cachedSects = data.sects;
    }

    container.innerHTML = `
      <h3>Thiên Hạ Tông Môn</h3>
      <p class="muted">Gia nhập Tông Môn phù hợp với đạo lộ của bạn để nhận gia trì vĩnh viễn.</p>
      <div class="card-grid">
        ${cachedSects
          .map((s) => {
            const joined = player && player.sect_code === s.code;
            return `
            <div class="item-card ${joined ? "equipped" : ""}">
              <div>
                <div class="item-top">
                  <span class="item-title">${s.name}</span>
                  <span class="rarity">${s.min_realm_name}+</span>
                </div>
                <p class="item-desc">${s.description}</p>
              </div>
              <div class="item-footer">
                <span class="tm-joined-note">${joined ? "Đang thuộc tông môn này" : ""}</span>
                ${
                  joined
                    ? `<span class="badge badge-ok">Đã Gia Nhập</span>`
                    : `<button class="btn btn-jade btn-sm tm-join" data-code="${s.code}">Bái Nhập</button>`
                }
              </div>
            </div>`;
          })
          .join("")}
      </div>
    `;

    container.querySelectorAll(".tm-join").forEach((b) => {
      b.onclick = () => joinSect(b.dataset.code);
    });
  }

  window.GameCore.registerMenu("tong_mon", {
    render,
    onPlayerUpdate: (p) => { if (mountEl) render(mountEl, p); },
  });
})();
