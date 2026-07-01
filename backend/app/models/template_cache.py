import datetime
from typing import Optional

from sqlalchemy import BigInteger, DateTime, func
from sqlalchemy.dialects.mysql import DECIMAL, JSON, VARCHAR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class VendorLayoutTemplate(Base):
    """
    版式模板缓存表 — vendor_layout_templates

    宪法 4.2 特征哈希缓存：
    - 命中缓存则直接局部OCR切片 (0.5s) + 轻量LLM验证 (1s) = ≤1.5s/张
    - 匹配计数 + 命中率统计
    """
    __tablename__ = "vendor_layout_templates"

    template_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    vendor_name: Mapped[str] = mapped_column(VARCHAR(200), nullable=False, comment="供应商名称")
    feature_hash: Mapped[str] = mapped_column(
        VARCHAR(64), nullable=False, comment="特征哈希（SHA-256 表头+坐标+金额位）"
    )
    dept_id: Mapped[str] = mapped_column(VARCHAR(10), nullable=False, comment="部门标签")
    layout_json: Mapped[dict] = mapped_column(JSON, nullable=False, comment="坐标与映射关系")
    match_count: Mapped[int] = mapped_column(
        BigInteger, default=0, comment="累计匹配次数"
    )
    hit_rate: Mapped[float] = mapped_column(
        DECIMAL(5, 4), default=0.0000, comment="缓存命中率"
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(6), server_default=func.now(6)
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(6), server_default=func.now(6), onupdate=func.now(6)
    )
