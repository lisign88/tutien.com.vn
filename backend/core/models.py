from datetime import datetime, timezone
from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Player(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    dao_hieu: Mapped[str] = mapped_column(String(80), nullable=False)

    # Tư chất & Nguyên tố (10 nguyên tố, 6 bậc tư chất: tiên, thiên, cực, thượng, trung, hạ)
    aptitude_code: Mapped[str] = mapped_column(String(20), default="ha")
    aptitude_name: Mapped[str] = mapped_column(String(40), default="Hạ Phẩm")
    elements: Mapped[str] = mapped_column(String(200), default="Kim,Mộc,Thủy,Hỏa,Thổ")
    linh_can: Mapped[str] = mapped_column(String(120), nullable=False)
    linh_can_bonus: Mapped[int] = mapped_column(Integer, default=100)

    # Tông môn
    sect_code: Mapped[str] = mapped_column(String(40), default="tan_tu")

    # Cảnh giới (30 cấp chính: realm_index 0..29, hoặc 30 = Đỉnh Phong Vĩnh Hằng)
    # realm_stage:
    # - Luyện Thể (0): 1..10 (10 = Cực Cảnh)
    # - Trúc Cơ (1): 1..12 (10 = Cực, 11 = Thiên, 12 = Tiên)
    # - Kim Đan (2): 1..12 (phụ thuộc Trúc Cơ peak & tư chất)
    # - Cấp 4..30 (3..29): 1..4 (1: Sơ Kỳ, 2: Trung Kỳ, 3: Thượng Kỳ, 4: Viên Mãn)
    realm_index: Mapped[int] = mapped_column(Integer, default=0)
    realm_stage: Mapped[int] = mapped_column(Integer, default=1)
    luyen_the_peak: Mapped[int] = mapped_column(Integer, default=0)
    truc_co_peak: Mapped[int] = mapped_column(Integer, default=0)
    kim_dan_peak: Mapped[int] = mapped_column(Integer, default=0)

    tu_vi: Mapped[int] = mapped_column(BigInteger, default=0)
    max_tu_vi: Mapped[int] = mapped_column(BigInteger, default=100)

    # Chỉ số chiến đấu
    hp: Mapped[int] = mapped_column(BigInteger, default=120)
    max_hp: Mapped[int] = mapped_column(BigInteger, default=120)
    atk: Mapped[int] = mapped_column(BigInteger, default=18)
    defense: Mapped[int] = mapped_column(BigInteger, default=8)
    stamina: Mapped[int] = mapped_column(Integer, default=100)
    max_stamina: Mapped[int] = mapped_column(Integer, default=100)

    # Tài nguyên & Thành tích
    linh_thach: Mapped[int] = mapped_column(BigInteger, default=60)
    breakthrough_bonus: Mapped[int] = mapped_column(Integer, default=0)
    wins: Mapped[int] = mapped_column(Integer, default=0)
    losses: Mapped[int] = mapped_column(Integer, default=0)

    # Nghề Luyện Đan (7 cấp: 0..6, mỗi cấp 9 tinh: 1..9, độ thuần thục lưu JSON)
    alchemy_rank: Mapped[int] = mapped_column(Integer, default=0)
    alchemy_star: Mapped[int] = mapped_column(Integer, default=1)
    alchemy_mastery: Mapped[str] = mapped_column(Text, default="{}")

    # Thần Thức, Ngộ Đạo & Buff/Debuff chiến đấu tạm thời từ Đan Dược
    than_thuc: Mapped[int] = mapped_column(Integer, default=10)
    enlightenment_turns: Mapped[int] = mapped_column(Integer, default=0)
    enlightenment_mult: Mapped[int] = mapped_column(Integer, default=100)  # 200 = x2, 300 = x3
    temp_atk_pct: Mapped[int] = mapped_column(Integer, default=0)
    temp_buff_battles: Mapped[int] = mapped_column(Integer, default=0)
    debuff_battles: Mapped[int] = mapped_column(Integer, default=0)
    debuff_pct: Mapped[int] = mapped_column(Integer, default=0)

    # Luyện Võ: Công Pháp, Võ Học, Pháp Thuật, Thần Thông (JSON)
    martial_data: Mapped[str] = mapped_column(Text, default="{}")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)

    inventory: Mapped[list["InventoryItem"]] = relationship(
        "InventoryItem", back_populates="player", cascade="all, delete-orphan"
    )
    logs: Mapped[list["CultivationLog"]] = relationship(
        "CultivationLog", back_populates="player", cascade="all, delete-orphan"
    )


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id", ondelete="CASCADE"), index=True)
    item_code: Mapped[str] = mapped_column(String(50), nullable=False)
    item_name: Mapped[str] = mapped_column(String(100), nullable=False)
    item_type: Mapped[str] = mapped_column(String(30), nullable=False)
    rarity: Mapped[str] = mapped_column(String(30), default="Phàm Phẩm")
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    is_equipped: Mapped[bool] = mapped_column(Boolean, default=False)
    # Phẩm chất riêng cho Đan Dược (ha, trung, thuong, cuc, thien, tien), tạp chất (%), và Lôi Kiếp
    quality_code: Mapped[str] = mapped_column(String(20), default="")
    impurity: Mapped[int] = mapped_column(Integer, default=0)
    thunder_forged: Mapped[bool] = mapped_column(Boolean, default=False)

    player: Mapped["Player"] = relationship("Player", back_populates="inventory")


class CultivationLog(Base):
    __tablename__ = "cultivation_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(30), default="tu_luyen")
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    player: Mapped["Player"] = relationship("Player", back_populates="logs")
