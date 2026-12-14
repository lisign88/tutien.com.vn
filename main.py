from contextlib import asynccontextmanager
from pathlib import Path
import threading
import time
import webbrowser

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from backend.core.config import APP_HOST, APP_PORT, AUTO_OPEN_BROWSER
from backend.core.database import check_db_connection, init_db

# Gắn từng cành Backend riêng biệt theo từng Menu
from backend.menus.auth.routes import router as auth_router
from backend.menus.dong_phu.routes import router as dong_phu_router
from backend.menus.bi_canh.routes import router as bi_canh_router
from backend.menus.tui_do.routes import router as tui_do_router
from backend.menus.van_bao_cac.routes import router as van_bao_cac_router
from backend.menus.tong_mon.routes import router as tong_mon_router
from backend.menus.bang_xep_hang.routes import router as bang_xep_hang_router

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ok, msg = check_db_connection()
    if ok:
        init_db()
        print(f"[DB] {msg} - Đã khởi tạo & đồng bộ bảng PostgreSQL.")
    else:
        print(f"[CẢNH BÁO DB] {msg}")
        print("[GỢI Ý] Hãy kiểm tra DATABASE_URL trong file .env.")
    yield


app = FastAPI(
    title="Vạn Cổ Tiên Đồ - Game Tu Tiên (Kiến trúc Cành Cây)",
    description="30 Cảnh Giới · 10 Nguyên Tố · 6 Tư Chất · FastAPI + PostgreSQL",
    version="2.0.0",
    lifespan=lifespan,
)

# Đăng ký từng cành API độc lập
app.include_router(auth_router)
app.include_router(dong_phu_router)
app.include_router(bi_canh_router)
app.include_router(tui_do_router)
app.include_router(van_bao_cac_router)
app.include_router(tong_mon_router)
app.include_router(bang_xep_hang_router)

# Phục vụ Static Frontend (cũng chia theo từng cành menu)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.middleware("http")
async def no_cache_static(request: Request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(str(STATIC_DIR / "index.html"))


def _open_browser_delayed(url: str) -> None:
    time.sleep(1.2)
    webbrowser.open(url)


if __name__ == "__main__":
    url = f"http://{APP_HOST}:{APP_PORT}"
    print("=" * 60)
    print("  VẠN CỔ TIÊN ĐỒ - GAME TU TIÊN (30 CẢNH GIỚI · CÀNH CÂY)")
    print(f"  Truy cập game tại: {url}")
    print(f"  Tài liệu API Docs: {url}/docs")
    print("=" * 60)

    if AUTO_OPEN_BROWSER:
        threading.Thread(target=_open_browser_delayed, args=(url,), daemon=True).start()

    uvicorn.run("main:app", host=APP_HOST, port=APP_PORT, reload=False)
