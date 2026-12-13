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

  function renderSidebar(p) {
    document.getElementById("realmSeal").textContent = p.realm_seal || "體";
    document.getElementById("pDaoHieu").textContent = p.dao_hieu;
    document.getElementById("pRealm").textContent = p.realm_display;
    document.getElementById("pSect").textContent = `🏯 ${p.sect_name}`;

    const aptEl = document.getElementById("pAptitude");
    aptEl.textContent = p.aptitude_name;
    aptEl.style.color = p.aptitude_color || "#e5c158";

    document.getElementById("pElements").innerHTML = (p.elements || [])
      .map((e) => `<span class="elem-pill" style="color:${e.color}">${e.name}</span>`)
      .join("");

    document.getElementById("pCultSpeed").textContent = `Tốc độ tu luyện: x${p.cultivation_multiplier}`;

    const peaks = [];
    if (p.luyen_the_peak >= 10) peaks.push(`Luyện Thể Cực Cảnh T${p.luyen_the_peak}`);
    if (p.truc_co_peak > 0) peaks.push(`Trúc Cơ T${p.truc_co_peak}`);
    if (p.kim_dan_peak > 0) peaks.push(`Kim Đan T${p.kim_dan_peak}`);
    document.getElementById("pPeaks").innerHTML = peaks
      .map((txt) => `<span class="peak-chip">${txt}</span>`)
      .join("");

    document.getElementById("pTuViText").textContent = `${p.tu_vi.toLocaleString()} / ${p.max_tu_vi.toLocaleString()}`;
    document.getElementById("pTuViBar").style.width = `${Math.min(100, (p.tu_vi / Math.max(1, p.max_tu_vi)) * 100)}%`;

    document.getElementById("pHpText").textContent = `${p.hp.toLocaleString()} / ${p.max_hp.toLocaleString()}`;
    document.getElementById("pHpBar").style.width = `${Math.min(100, (p.hp / Math.max(1, p.max_hp)) * 100)}%`;

    document.getElementById("pStaminaText").textContent = `${p.stamina} / ${p.max_stamina}`;
    document.getElementById("pStaminaBar").style.width = `${Math.min(100, (p.stamina / Math.max(1, p.max_stamina)) * 100)}%`;

    document.getElementById("pAtk").textContent = p.atk.toLocaleString();
    document.getElementById("pDef").textContent = p.defense.toLocaleString();
    document.getElementById("pLinhThach").textContent = p.linh_thach.toLocaleString();
    document.getElementById("pRecord").textContent = `${p.wins}T / ${p.losses}B`;
  }

  function updatePlayer(newPlayer) {
    player = newPlayer;
    renderSidebar(player);
    const current = menuRegistry[activeMenu];
    if (current && typeof current.onPlayerUpdate === "function") {
      current.onPlayerUpdate(player);
    }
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
    renderSidebar(p);
    await switchMenu("dong_phu");
    await refreshLogs();
  }

  function logout() {
    if (menuRegistry[activeMenu]?.onLeave) menuRegistry[activeMenu].onLeave();
    window.GameAPI.setToken("");
    player = null;
    document.getElementById("gameView").classList.add("hidden");
    document.getElementById("btnLogout").classList.add("hidden");
    document.getElementById("authMount").classList.remove("hidden");
    if (window.MenuAuth) window.MenuAuth.render(document.getElementById("authMount"));
  }

  async function doQuickMeditate() {
    try {
      const data = await window.GameAPI.request("/dong-phu/meditate", { method: "POST" });
      updatePlayer(data.player);
      showToast(data.result.message);
      refreshLogs();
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
