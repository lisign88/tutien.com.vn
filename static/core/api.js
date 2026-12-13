// Thân cây Frontend: Giao tiếp API dùng chung cho mọi cành menu
window.GameAPI = (() => {
  const BASE = "/api";
  let token = localStorage.getItem("tutien_token") || "";

  function setToken(newToken) {
    token = newToken || "";
    if (token) localStorage.setItem("tutien_token", token);
    else localStorage.removeItem("tutien_token");
  }

  function getToken() {
    return token;
  }

  async function request(path, options = {}) {
    const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
    if (token) headers["Authorization"] = `Bearer ${token}`;
    const res = await fetch(`${BASE}${path}`, { ...options, headers });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || "Có lỗi xảy ra khi gọi máy chủ.");
    }
    return data;
  }

  return { request, setToken, getToken };
})();
