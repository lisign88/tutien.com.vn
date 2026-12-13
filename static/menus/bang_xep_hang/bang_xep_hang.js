// Cành Frontend: Menu Thiên Kiêu Bảng (Bảng Xếp Hạng)
(() => {
  async function render(container) {
    container.innerHTML = `
      <div class="panel-head-row">
        <h3>Thiên Kiêu Bảng (PostgreSQL Live)</h3>
        <button id="bxhRefreshBtn" class="btn btn-ghost btn-sm">🔄 Làm mới</button>
      </div>
      <table class="rank-table">
        <thead>
          <tr>
            <th>Hạng</th>
            <th>Đạo Hiệu</th>
            <th>Cảnh Giới</th>
            <th>Tư Chất & Nguyên Tố</th>
            <th>Tông Môn</th>
            <th>Thắng</th>
          </tr>
        </thead>
        <tbody id="bxhTableBody">
          <tr><td colspan="6" class="muted">Đang tải bảng xếp hạng...</td></tr>
        </tbody>
      </table>
    `;

    document.getElementById("bxhRefreshBtn").onclick = () => loadRows();
    await loadRows();
  }

  async function loadRows() {
    try {
      const data = await window.GameAPI.request("/bang-xep-hang/top");
      const tbody = document.getElementById("bxhTableBody");
      if (!tbody) return;
      tbody.innerHTML = data.leaderboard
        .map(
          (r) => `
          <tr>
            <td><b>#${r.rank}</b></td>
            <td class="text-gold"><b>${r.dao_hieu}</b></td>
            <td>${r.realm_display}</td>
            <td>
              <b style="color:${r.aptitude_color}">${r.aptitude_name}</b>
              <div style="font-size:11.5px;color:var(--muted)">${r.elements}</div>
            </td>
            <td>${r.sect_name}</td>
            <td>${r.wins}</td>
          </tr>`
        )
        .join("");
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  window.GameCore.registerMenu("bang_xep_hang", { render });
})();
