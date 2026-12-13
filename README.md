# Vạn Cổ Tiên Đồ — Game Tu Tiên (Python FastAPI + PostgreSQL)

Game Tu Tiên web-based được xây dựng đúng theo cấu trúc kiến trúc:

```
Frontend (static: HTML + CSS + JS)
          ▲
          │ HTTP / REST API
          ▼
Backend (FastAPI - main.py + backend/)
          ▲
          │ SQLAlchemy ORM (.env)
          ▼
Database (PostgreSQL - Offline Local hoặc Online Neon)
```

## Cấu trúc thư mục

- `main.py` — File khởi chạy chính (API FastAPI + tự mở trình duyệt + phục vụ Frontend).
- `start.bat` — File chạy nhanh 1-click trên Windows (tự tạo `.venv`, cài thư viện, chạy `main.py`).
- `.env` / `.env.example` — Cấu hình kết nối **PostgreSQL** (hỗ trợ cả **Offline Local** lẫn **Online Neon**).
- `backend/`
  - `config.py` — Đọc cấu hình từ `.env`.
  - `database.py` — Kết nối PostgreSQL qua SQLAlchemy (`pg8000` / `psycopg`), tự xử lý SSL cho Neon.
  - `models.py` — Các bảng PostgreSQL: `players`, `inventory_items`, `cultivation_logs`.
  - `game_data.py` — Cảnh giới (Luyện Khí → Độ Kiếp), Linh căn, Tông môn, Bí cảnh, Vạn Bảo Các.
  - `game_logic.py` — Logic tu luyện, kỳ ngộ, đột phá & độ thiên kiếp, đánh yêu thú, túi đồ, tông môn.
  - `routes.py` — REST API (`/api/...`).
- `static/`
  - `index.html`, `style.css`, `app.js` — Giao diện Thủy Mặc Tiên Hiệp.

## Cách cấu hình PostgreSQL (`.env`)

### Cách 1: Online miễn phí với Neon (nhanh nhất, không cần cài PostgreSQL trên máy)
1. Truy cập https://neon.tech → tạo project miễn phí → copy **Connection String**.
2. Mở file `.env`, dán vào dòng `DATABASE_URL=...`:
   ```env
   DATABASE_URL=postgresql://user:password@ep-xxx.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
   ```

### Cách 2: Offline (PostgreSQL cài trên máy local)
1. Tạo database tên `tu_tien` trong pgAdmin hoặc `psql`:
   ```sql
   CREATE DATABASE tu_tien;
   ```
2. Cập nhật tài khoản/mật khẩu trong `.env`:
   ```env
   DATABASE_URL=postgresql+pg8000://postgres:MAT_KHAU_CUA_BAN@localhost:5432/tu_tien
   ```

## Cách chạy game

- **Cách nhanh nhất (Windows):** Nháy đúp vào file `start.bat`.
- **Chạy bằng terminal:**
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt
  .\.venv\Scripts\python.exe main.py
  ```
- Mở trình duyệt tại: `http://127.0.0.1:8000` (API Docs: `http://127.0.0.1:8000/docs`).
