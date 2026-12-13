// Cành Frontend: Menu Đăng Nhập & Nhập Đạo
window.MenuAuth = (() => {
  let mode = "login";

  function render(container) {
    container.innerHTML = `
      <div class="auth-container">
        <div class="auth-card glass">
          <div class="auth-tabs">
            <button id="authTabLogin" class="auth-tab-btn ${mode === "login" ? "active" : ""}">Đăng Nhập</button>
            <button id="authTabReg" class="auth-tab-btn ${mode === "register" ? "active" : ""}">Nhập Đạo (Đăng Ký)</button>
          </div>

          <form id="authLoginForm" class="${mode === "login" ? "" : "hidden"}">
            <div class="auth-field">
              <label>Tài khoản</label>
              <input type="text" id="authLoginUser" required placeholder="vd: hanlap" autocomplete="username" />
            </div>
            <div class="auth-field">
              <label>Mật khẩu</label>
              <input type="password" id="authLoginPass" required placeholder="••••••" autocomplete="current-password" />
            </div>
            <button type="submit" class="btn btn-gold btn-full">Bước Vào Tiên Giới</button>
          </form>

          <form id="authRegForm" class="${mode === "register" ? "" : "hidden"}">
            <div class="auth-field">
              <label>Tài khoản (viết liền, không dấu)</label>
              <input type="text" id="authRegUser" required minlength="3" placeholder="vd: tieuviem" />
            </div>
            <div class="auth-field">
              <label>Đạo Hiệu (Tên nhân vật)</label>
              <input type="text" id="authRegDaoHieu" required minlength="2" placeholder="vd: Hàn Lập Đạo Nhân" />
            </div>
            <div class="auth-field">
              <label>Mật khẩu</label>
              <input type="password" id="authRegPass" required minlength="4" placeholder="Ít nhất 4 ký tự" />
            </div>
            <p class="auth-hint">
              Khi nhập đạo sẽ ngẫu nhiên thức tỉnh <b>1 trong 6 bậc Tư Chất</b> (Hạ → Tiên) và <b>10 Nguyên Tố</b> (Ngũ Hành, Phong, Lôi, Quang, Ám, và <b>Vô</b> nghìn năm có một)!
            </p>
            <button type="submit" class="btn btn-jade btn-full">Khai Mở Tiên Đồ</button>
          </form>

          <div id="authErrBox" class="auth-error hidden"></div>
        </div>
      </div>
    `;

    document.getElementById("authTabLogin").onclick = () => { mode = "login"; render(container); };
    document.getElementById("authTabReg").onclick = () => { mode = "register"; render(container); };

    document.getElementById("authLoginForm").onsubmit = async (e) => {
      e.preventDefault();
      try {
        const data = await window.GameAPI.request("/auth/login", {
          method: "POST",
          body: JSON.stringify({
            username: document.getElementById("authLoginUser").value,
            password: document.getElementById("authLoginPass").value,
          }),
        });
        window.GameAPI.setToken(data.token);
        window.GameCore.enterGame(data.player);
      } catch (err) {
        showErr(err.message);
      }
    };

    document.getElementById("authRegForm").onsubmit = async (e) => {
      e.preventDefault();
      try {
        const data = await window.GameAPI.request("/auth/register", {
          method: "POST",
          body: JSON.stringify({
            username: document.getElementById("authRegUser").value,
            dao_hieu: document.getElementById("authRegDaoHieu").value,
            password: document.getElementById("authRegPass").value,
          }),
        });
        window.GameAPI.setToken(data.token);
        window.GameCore.showToast(`Thức tỉnh: ${data.player.linh_can}!`);
        window.GameCore.enterGame(data.player);
      } catch (err) {
        showErr(err.message);
      }
    };
  }

  function showErr(msg) {
    const el = document.getElementById("authErrBox");
    if (!el) return;
    el.textContent = msg;
    el.classList.remove("hidden");
  }

  return { render };
})();
