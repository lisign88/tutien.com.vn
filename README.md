# Vạn Cổ Tiên Đồ — Game Tu Tiên (v3.5.0)

Game Tu Tiên web-based xây dựng bằng **Python (FastAPI)**, **PostgreSQL** (hỗ trợ cả Local Offline lẫn Neon Online) và giao diện **HTML / CSS / JS** theo **kiến trúc Cành Cây** (mỗi menu độc lập 1 bộ Frontend + Backend riêng).

---

## Lịch sử phiên bản (Changelog)

### v3.5.0 — Giao Diện Thông Minh, Gọn Gàng & Tìm Kiếm Nhanh
- **Mặc định chỉ hiện thứ dùng được ngay:** `🔥 Luyện Đan` mặc định mở tab *Đã Mở Khóa*; `🥋 Luyện Võ` mặc định mở tab *Của Tôi / Có Thể Học* (tự đưa kỹ năng Đang Dùng → Đã Học lên đầu); muốn xem đủ 27 đan / 42 bí kíp chỉ cần bấm nút *Tất Cả*.
- **Gom toàn bộ bộ lọc vào 1 thanh công cụ gọn (`smart-toolbar`):** dropdown chọn nhóm/loại/tác dụng + ô **🔍 Tìm nhanh theo tên** ở cả Luyện Đan, Luyện Võ, Túi Càn Khôn và Vạn Bảo Các.
- **Thu gọn khu kỹ năng đang vận hành** thành 1 dải 5 ô ngang sạch sẽ thay cho 2 hộp lớn.

### v3.4.0 — Kho 42 Bí Kíp & 4 Tác Dụng Chiến Đấu (Đánh Nhau · Phòng Thủ · Thân Pháp · Bảo Mệnh)
- Mở rộng lên **42 bí kíp**: **12 Công Pháp** (5 Luyện Khí, 4 Luyện Thể, 3 Song Tu Thể-Khí), **11 Võ Học**, **10 Pháp Thuật (Kim Đan+)**, **9 Thần Thông**.
- Mỗi hệ Võ Học / Pháp Thuật / Thần Thông đều có đủ **4 tác dụng chiến đấu thực chiến trong Bí Cảnh**:
  - **⚔️ Đánh Nhau:** sát thương cao, xuyên giáp, bạo kích.
  - **🛡️ Phòng Thủ:** giảm sát thương yêu thú đánh vào & phản sát thương hộ thể (*Kim Chung Tráo, Thái Cực Hóa Kình, Huyền Băng Hộ Thuẫn, Hỗn Độn Chung...*).
  - **💨 Thân Pháp:** né tránh hoàn toàn đòn đánh của yêu thú (*Lăng Ba Vi Bộ, Ảnh Bộ Mê Tung, Ngự Kiếm Phi Hành, Côn Bằng Cực Tốc...*).
  - **💎 Bảo Mệnh:** thoát chết khi sắp gục ngã, hồi ngược 32%–100% HP & phản kích (*Quy Tức Bảo Mệnh Công, Thế Thân Khôi Lỗi Thuật, Tích Huyết Trọng Sinh, Nghịch Chuyển Thời Không...*).
- Thêm thanh lọc theo **4 Tác Dụng** ngay trong Diễn Võ Trường.

### v3.3.0 — Giảm Độ Trễ 3–5x & Kết Hợp 2 Công Pháp (Luyện Khí + Luyện Thể)
- **Tối ưu tốc độ bấm siêu mượt:**
  - Tắt `pool_pre_ping` thừa trên Neon PostgreSQL (bỏ query `SELECT 1` lặp lại mỗi lần bấm), dùng `joinedload(Player.inventory)` gộp truy vấn, bỏ `db.refresh` thừa.
  - Frontend tái sử dụng dữ liệu trả về từ POST (không gọi lại `GET /status` và `GET /api/logs` sau mỗi lần bấm) + chống bấm đúp.
- **Dùng 2 Công Pháp cùng lúc:** hỗ trợ kích hoạt song song **1 Công Pháp Luyện Khí** + **1 Công Pháp Luyện Thể** (tự động kích hoạt **✨ Cộng Hưởng Thể-Khí Song Tu: +15% tốc độ Tu Luyện, +10% Công/Thủ**!).

### v3.2.0 — Đại Hệ Thống Luyện Võ (Công Pháp · Võ Học · Pháp Thuật · Thần Thông)
- **4 đại hệ võ đạo** có phân 6 Phẩm Chất (`Hạ → Tiên`) & luyện tập tăng Thuần Thục (`Sơ Nhập → Xuất Thần Nhập Hóa`):
  1. **📖 Công Pháp** (tu luyện chính): chia 3 loại *Luyện Khí* (dễ nhất), *Luyện Thể* (trung bình) và *Song Tu Thể-Khí* (hiếm nhất, khó luyện nhất nhưng mạnh toàn diện).
  2. **🥋 Võ Học:** đánh nhau từ cấp thấp, luyện đạt 100% sẽ đột phá **Tầng Võ Ý không giới hạn** để đánh vượt lên cả cảnh giới cao!
  3. **🔮 Pháp Thuật:** kỹ năng đánh nhau chủ lực từ **Kim Đan trở lên**.
  4. **⚡ Thần Thông:** chỉ có được qua **Tự Ngộ / Đốn Ngộ** hoặc **Thỉnh Giáo Trưởng Bối Tông Môn** (Truyền Thừa), sát thương & hiệu ứng đặc biệt, có **hồi chiêu theo trận**.
- **Đa nguồn học:** Tán Tu có sẵn, Tông Môn, Trân Bảo Các, đánh nhau đoạt bí kíp tại Bí Cảnh (22% rơi), Tự Ngộ & Truyền Thừa Trưởng Bối.

### v3.1.0 — 27 Đan Dược Thuộc 7 Nhóm Tác Dụng Chuyên Biệt
- **7 nhóm đan dược** có bộ lọc riêng ngay trong Đan Phòng:
  1. **Tăng Tu Vi** (12 loại từ Luyện Thể đến Đỉnh Cao Tiên Giới).
  2. **Chữa Thương** (3 cấp: *Hồi Xuân Đan*, *Sinh Cơ Ngọc Lộ Đan*, *Cửu Chuyển Hoàn Hồn Đan* — giải trừ trạng thái Suy Yếu).
  3. **Ngộ Đạo** (bậc cao: *Ngộ Đạo Cổ Trà Đan* x2 Tu Vi 10 lượt, *Thiên Đạo Ngộ Tâm Đan* x3 Tu Vi 15 lượt).
  4. **Tăng Thần Thức** (*Định Thần Linh Đan*, *Thái Thanh Thần Thức Đan* — yêu cầu **Nguyên Anh+** mới luyện & dùng được; tăng Bạo Kích & kháng Đan Lôi Kiếp).
  5. **Tăng Cường Thể Chất** (*Tẩy Tủy Phạt Mao Đan*, *Huyết Khí Đại Đan*, *Long Tượng Luyện Thể Đan*).
  6. **Tăng Lực Chiến Tạm Thời có Tác Dụng Phụ** (*Cuồng Bạo Huyết Đan*, *Thiên Ma Giải Thể Đan* — bộc phát Công Kích 3 trận, mất HP & Suy Yếu sau khi hết thuốc).
  7. **Đan Đặc Biệt cho Công Pháp Đặc Biệt** (*Thái Thanh Thanh Tâm Đan*, *Kiếm Tâm Thông Minh Đan*, *Hỗn Độn Nguyên Khí Đan*).

### v3.0.0 — Đại Hệ Thống Luyện Đan Đạo
- **14 Đan Dược chuyên biệt** trải dài qua các cảnh giới (từ *Luyện Thể Tán* đến *Hỗn Độn Đạo Đan*).
- **7 Cấp Luyện Đan × 9 Tinh:** *Phụ Trợ → Học Đồ → Đại Sư → Tông Sư → Đan Vương → Đan Thánh → Đan Đế* (mỗi cấp 1 → 9 Tinh).
- **Luyện tập thuần thục & thăng cấp:** phải luyện đan bậc thấp đạt thuần thục ≥ 80% và tỉ lệ thành đan > 80% mới mở khóa luyện đan bậc trên; đạt thuần thục ≥ 90% + luyện thành công đan bậc trên 3 lần mới được thăng Đại Cấp Luyện Đan Sư.
- **6 Phẩm Chất Đan (Hạ → Tiên) + Tạp Chất + Đan Lôi Kiếp:** đan phẩm chất càng cao càng ít tạp chất và dược lực càng mạnh (`0.7x` → `3.2x`); đan từ bậc Đại Sư trở lên đạt phẩm chất Cực/Thiên/Tiên sẽ giáng **Đan Lôi Kiếp** tôi luyện (+20% dược lực nếu vượt qua).
- **14 Dược Liệu 7 bậc:** kiếm từ Vạn Bảo Các (có bộ lọc) hoặc đánh Yêu Thú ở 6 Bí Cảnh (65% tỉ lệ rơi).
- **5 Lò Luyện Đan:** bắt buộc trang bị Lò để luyện đan; có thể mua ở Vạn Bảo Các hoặc tự rèn trong Luyện Khí, hiển thị tại menu `👤 Cá Nhân`.

### v2.2.0 — Menu Cá Nhân & Tối Ưu Động Phủ
- **Thêm menu chính `👤 Cá Nhân`** (`static/menus/ca_nhan/`): xem đầy đủ hồ sơ tu sĩ, tư chất, nguyên tố, thông số chiến đấu, nền móng cực cảnh (Luyện Thể / Trúc Cơ / Kim Đan) và trang bị đang đeo (Pháp Bảo, Công Pháp) kèm nút gỡ nhanh.
- **Đưa `🎒 Túi Càn Khôn` vào bên trong `✨ Động Phủ`**: gộp toàn bộ hoạt động tu luyện & quản lý đồ đạc về Động Phủ.
- Đổi tên tab **Bế Quan Tu Luyện** thành **Tu Luyện** cho gọn gàng.

### v2.1.0 — Mở Rộng Động Phủ: Luyện Đan · Luyện Võ · Luyện Khí
- **Đan Phòng (Luyện Đan):** tự luyện chế 5 loại Đan Dược với giá rẻ hơn Vạn Bảo Các, cộng tỉ lệ theo nguyên tố (`Hỏa`, `Mộc`, `Vô`) & tông môn Đan Đỉnh Cốc, có 20% xuất Cực Phẩm x2 viên (`backend/menus/dong_phu/luyen_dan.py`).
- **Diễn Võ Trường (Luyện Võ):** 3 bài luyện tăng vĩnh viễn Công Kích, Phòng Thủ và Sinh Lực tối đa, có 18% cơ hội Đốn Ngộ Võ Ý x2 (`backend/menus/dong_phu/luyen_vo.py`).
- **Khí Phòng (Luyện Khí):** tự rèn 4 loại Pháp Bảo (từ Thanh Phong Kiếm đến Tru Tiên Cổ Kiếm), cộng tỉ lệ theo nguyên tố (`Kim`, `Hỏa`, `Lôi`, `Vô`), có 20% xuất Khí Linh cộng hưởng tăng vĩnh viễn Công Kích (`backend/menus/dong_phu/luyen_khi.py`).
- Chỉ chỉnh sửa đúng 1 cành `dong_phu/` (cả Backend & Frontend), không đụng chạm bất kỳ menu nào khác.

### v2.0.0 — Kiến trúc Cành Cây & Đại Thế Giới Tu Tiên
- **Tái cấu trúc theo kiểu Cành Cây:** tách riêng từng menu thành 1 thư mục độc lập ở cả `backend/menus/` và `static/menus/` để dễ bảo trì, không lỗi chồng chéo.
- **Hệ thống 10 Nguyên Tố (tùy duyên):**
  - Ngũ Hành phổ biến: `Kim`, `Mộc`, `Thủy`, `Hỏa`, `Thổ`.
  - Biến dị hiếm: `Phong`, `Lôi`, `Quang`, `Ám`.
  - Nghìn năm có một (1/1000): `Vô`.
- **6 Bậc Tư Chất:** `Tiên` > `Thiên` > `Cực` > `Thượng` > `Trung` > `Hạ` (phân định theo số lượng nguyên tố và nguyên tố cụ thể).
- **30 Cấp Cảnh Giới Tu Tiên:**
  - **Cấp 1 — Luyện Thể:** 10 tầng (Tầng 10 là *Cực Cảnh* cho tư chất Thượng trở lên).
  - **Cấp 2 — Trúc Cơ:** 12 tầng (Tầng 10 Cực, 11 Thiên, 12 Tiên).
  - **Cấp 3 — Kim Đan:** 12 tầng, khóa trần theo tầng Trúc Cơ đã đạt (Trúc Cơ 12 mới lên được Kim Đan 12).
  - **Cấp 4 → 30:** *Nguyên Anh → Đạo Tổ*, mỗi cấp 4 giai đoạn (`Sơ Kỳ`, `Trung Kỳ`, `Thượng Kỳ`, `Viên Mãn`).
- **Thêm menu mới:** `Thiên Đạo Đồ Giám` (`static/menus/do_giam/`) tra cứu toàn bộ Nguyên Tố, Tư Chất và 30 Cảnh Giới.
- **Nâng cấp PostgreSQL:** tự động migration thêm cột mới và nâng kiểu `BIGINT` cho các chỉ số tu vi/chiến lực lớn.

### v1.0.0 — Bản Khởi Tạo
- Xây dựng lõi **FastAPI + PostgreSQL + Static HTML/JS** theo sơ đồ kiến trúc cơ bản.
- Hỗ trợ cấu hình `.env` (PostgreSQL Offline Local & Online Neon) và file chạy nhanh `start.bat`.
- Các tính năng nền tảng: Đăng ký/Đăng nhập, Động Phủ tu luyện, Bí Cảnh đánh yêu thú, Túi Càn Khôn, Vạn Bảo Các, Tông Môn, Thiên Kiêu Bảng.

---

## Cấu trúc thư mục (Kiến trúc Cành Cây)

```text
Game tu tiên/
├── main.py                  # Gốc cây: gắn tất cả các cành API & mở web
├── start.bat                # Chạy nhanh 1-click trên Windows
├── .env / .env.example      # Cấu hình kết nối PostgreSQL
├── requirements.txt         # Thư viện Python
├── backend/
│   ├── core/                # Thân cây Backend (dùng chung)
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── security.py
│   │   ├── world_data.py
│   │   └── player_service.py
│   └── menus/               # Các cành Backend riêng từng Menu
│       ├── auth/            # Đăng nhập, Nhập đạo, Hồ sơ, Nhật ký
│       ├── dong_phu/        # Tu luyện, Điều tức, Đột phá 30 cảnh giới
│       ├── bi_canh/         # Đánh yêu thú
│       ├── tui_do/          # Dùng đan dược & Trang bị
│       ├── van_bao_cac/     # Cửa hàng
│       ├── tong_mon/        # Gia nhập Tông Môn
│       └── bang_xep_hang/   # Thiên Kiêu Bảng
└── static/
    ├── index.html           # Khung vỏ chính
    ├── core/                # Thân cây Frontend (base.css, api.js, app.js)
    └── menus/               # Các cành Frontend riêng từng Menu (js + css)
        ├── auth/
        ├── dong_phu/
        ├── bi_canh/
        ├── tui_do/
        ├── van_bao_cac/
        ├── tong_mon/
        ├── bang_xep_hang/
        └── do_giam/         # Thiên Đạo Đồ Giám (10 Nguyên Tố, 6 Tư Chất, 30 Cảnh Giới)
```

---

## Cách chạy game

1. Mở file `.env` và điền `DATABASE_URL` PostgreSQL (Neon Online hoặc PostgreSQL cài trên máy).
2. Nháy đúp vào `start.bat` (hoặc chạy `.\.venv\Scripts\python.exe main.py`).
3. Mở trình duyệt tại `http://127.0.0.1:8000` (xem tài liệu API tại `http://127.0.0.1:8000/docs`).
