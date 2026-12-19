import ssl
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from backend.core.config import DATABASE_URL


def _build_engine_args(raw_url: str) -> tuple[str, dict]:
    """Chuẩn hóa DATABASE_URL cho PostgreSQL (Local/Offline và Neon/Online)."""
    url = raw_url.strip()

    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]

    if url.startswith("postgresql://"):
        url = "postgresql+pg8000://" + url[len("postgresql://") :]

    connect_args: dict = {}

    if "+pg8000://" in url:
        parsed = urlparse(url)
        query_params = dict(parse_qsl(parsed.query))
        sslmode = query_params.pop("sslmode", None)
        query_params.pop("channel_binding", None)

        if sslmode and sslmode.lower() in ("require", "verify-ca", "verify-full"):
            ctx = ssl.create_default_context()
            if sslmode.lower() == "require":
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
            connect_args["ssl_context"] = ctx

        clean_query = urlencode(query_params)
        url = urlunparse(parsed._replace(query=clean_query))

    return url, connect_args


NORMALIZED_DB_URL, CONNECT_ARGS = _build_engine_args(DATABASE_URL)

engine = create_engine(
    NORMALIZED_DB_URL,
    connect_args=CONNECT_ARGS,
    pool_pre_ping=False,
    pool_recycle=240,
    pool_size=5,
    max_overflow=10,
    future=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _auto_migrate_postgres() -> None:
    """Tự động bổ sung cột mới và nâng kiểu BIGINT trên PostgreSQL nếu bảng đã tồn tại từ bản cũ."""
    if not engine.dialect.name.startswith("postgresql"):
        return

    statements = [
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS aptitude_code VARCHAR(20) DEFAULT 'ha'",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS aptitude_name VARCHAR(40) DEFAULT 'Hạ Phẩm'",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS elements VARCHAR(200) DEFAULT 'Kim,Mộc,Thủy,Hỏa,Thổ'",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS luyen_the_peak INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS truc_co_peak INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS kim_dan_peak INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS alchemy_rank INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS alchemy_star INTEGER DEFAULT 1",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS alchemy_mastery TEXT DEFAULT '{}'",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS than_thuc INTEGER DEFAULT 10",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS enlightenment_turns INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS enlightenment_mult INTEGER DEFAULT 100",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS temp_atk_pct INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS temp_buff_battles INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS debuff_battles INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS debuff_pct INTEGER DEFAULT 0",
        "ALTER TABLE players ADD COLUMN IF NOT EXISTS martial_data TEXT DEFAULT '{}'",
        "ALTER TABLE inventory_items ADD COLUMN IF NOT EXISTS quality_code VARCHAR(20) DEFAULT ''",
        "ALTER TABLE inventory_items ADD COLUMN IF NOT EXISTS impurity INTEGER DEFAULT 0",
        "ALTER TABLE inventory_items ADD COLUMN IF NOT EXISTS thunder_forged BOOLEAN DEFAULT FALSE",
        "ALTER TABLE players ALTER COLUMN tu_vi TYPE BIGINT",
        "ALTER TABLE players ALTER COLUMN max_tu_vi TYPE BIGINT",
        "ALTER TABLE players ALTER COLUMN hp TYPE BIGINT",
        "ALTER TABLE players ALTER COLUMN max_hp TYPE BIGINT",
        "ALTER TABLE players ALTER COLUMN atk TYPE BIGINT",
        "ALTER TABLE players ALTER COLUMN defense TYPE BIGINT",
        "ALTER TABLE players ALTER COLUMN linh_thach TYPE BIGINT",
    ]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))


def init_db() -> None:
    """Tạo toàn bộ bảng trong PostgreSQL và cập nhật schema nếu cần."""
    from backend.core import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _auto_migrate_postgres()


def check_db_connection() -> tuple[bool, str]:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Kết nối PostgreSQL thành công."
    except Exception as exc:
        return False, f"Không thể kết nối PostgreSQL: {exc}"
