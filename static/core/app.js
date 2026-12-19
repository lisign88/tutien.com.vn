// Thân cây Frontend: Quản lý nhân vật, điều hướng các cành menu độc lập
window.GameCore = (() => {
  let player = null;
  let activeMenu = "dong_phu";
  const menuRegistry = {};

  function registerMenu(key, moduleObj) {
    menuRegistry[key] = moduleObj;
  }

  function getPlayer() {
    return player;
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.add("hidden"), 3200);
  }

  async function checkHealth() {
    const badge = document.getElementById("dbStatusBadge");
    try {
      const data = await window.GameAPI.request("/health");
      if (data.status === "ok") {
        badge.textContent = "PostgreSQL: Đã kết nối";
        badge.className = "badge badge-ok";
      } else {
        badge.textContent = "PostgreSQL: Chưa kết nối (.env)";
        badge.className = "badge badge-err";
        badge.title = data.message;
      }
    } catch {
      badge.textContent = "Server ngoại tuyến";
      badge.className = "badge badge-err";
    }
  }

  function renderTopbarHud(p) {
    const hud = document.getElementById("topbarHud");
    if (!hud || !p) return;
    hud.classList.remove("hidden");
    document.getElementById("hudName").textContent = p.dao_hieu;
    document.getElementById("hudRealm").textContent = p.realm_display;
    document.getElementById("hudTuVi").textContent = `✨ ${p.tu_vi.toLocaleString()}/${p.max_tu_vi.toLocaleString()}`;
    document.getElementById("hudHp").textContent = `❤️ ${p.hp.toLocaleString()}/${p.max_hp.toLocaleString()}`;
    document.getElementById("hudStamina").textContent = `⚡ ${p.stamina}/${p.max_stamina}`;
    document.getElementById("hudLinhThach").textContent = `💎 ${p.linh_thach.toLocaleString()}`;
  }

  function updatePlayer(newPlayer) {
    player = newPlayer;
    renderTopbarHud(player);
    const current = menuRegistry[activeMenu];
    if (current && typeof current.onPlayerUpdate === "function") {
      current.onPlayerUpdate(player);
    }
  }

  function prependLog(category, message) {
    const el = document.getElementById("logList");
    if (!el || !message) return;
    const div = document.createElement("div");
    div.className = `log-entry cat-${category || "tu_luyen"}`;
    div.textContent = message;
    el.prepend(div);
    while (el.children.length > 40) el.removeChild(el.lastChild);
  }

  async function refreshLogs() {
    try {
      const data = await window.GameAPI.request("/logs");
      document.getElementById("logList").innerHTML = data.logs
        .map((l) => `<div class="log-entry cat-${l.category}">${l.message}</div>`)
        .join("");
    } catch {
      // ignore
    }
  }

  async function switchMenu(key) {
    if (activeMenu && menuRegistry[activeMenu]?.onLeave) {
      menuRegistry[activeMenu].onLeave();
    }
    activeMenu = key;
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.menu === key));

    const container = document.getElementById("menuContainer");
    const mod = menuRegistry[key];
    if (mod && typeof mod.render === "function") {
      await mod.render(container, player);
    }
  }

  async function enterGame(p) {
    player = p;
    document.getElementById("authMount").classList.add("hidden");
    document.getElementById("gameView").classList.remove("hidden");
    document.getElementById("btnLogout").classList.remove("hidden");
    renderTopbarHud(p);
    await switchMenu("dong_phu");
    await refreshLogs();
  }

  function logout() {
    if (menuRegistry[activeMenu]?.onLeave) menuRegistry[activeMenu].onLeave();
    window.GameAPI.setToken("");
    player = null;
    document.getElementById("gameView").classList.add("hidden");
    document.getElementById("btnLogout").classList.add("hidden");
    const hud = document.getElementById("topbarHud");
    if (hud) hud.classList.add("hidden");
    document.getElementById("authMount").classList.remove("hidden");
    if (window.MenuAuth) window.MenuAuth.render(document.getElementById("authMount"));
  }

  async function doQuickMeditate() {
    try {
      const data = await window.GameAPI.request("/dong-phu/meditate", { method: "POST" });
      updatePlayer(data.player);
      showToast(data.result.message);
      prependLog("tu_luyen", data.result.message);
    } catch (err) {
      showToast(err.message);
    }
  }

  async function bootstrap() {
    await checkHealth();
    if (window.MenuAuth) window.MenuAuth.render(document.getElementById("authMount"));

    if (window.GameAPI.getToken()) {
      try {
        const data = await window.GameAPI.request("/player/me");
        await enterGame(data.player);
      } catch {
        logout();
      }
    }
  }

  return {
    registerMenu,
    getPlayer,
    updatePlayer,
    prependLog,
    refreshLogs,
    switchMenu,
    enterGame,
    logout,
    showToast,
    doQuickMeditate,
    bootstrap,
  };
})();

window.addEventListener("DOMContentLoaded", () => window.GameCore.bootstrap());
