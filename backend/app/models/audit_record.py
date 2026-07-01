import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text, BigInteger, func
from sqlalchemy.types import DECIMAL as SaDecimal
from sqlalchemy.dialects.mysql import JSON, LONGTEXT, TINYINT, VARCHAR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class AuditRecord(Base):
    """
    统一数据总线表 — smart_audit_records

    宪法 3.1 混合存储契约：
    - 物理列：高速索引与对账（dept_id, associated_no, total_amount, raw_ocr_text）
    - JSON 黄金字段：llm_payload，大模型结构化输出直接灌入
    """
    __tablename__ = "smart_audit_records"

    record_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    dept_id: Mapped[str] = mapped_column(
        VARCHAR(10), nullable=False, index=True, comment="部门标签: FIN=财务, WS=车间"
    )
    operator: Mapped[str] = mapped_column(
        VARCHAR(50), nullable=False, default="操作员: 聂文龙", comment="当前登录人"
    )
    associated_no: Mapped[Optional[str]] = mapped_column(
        VARCHAR(64), index=True, comment="核心关联单号（发票号/送货单号）"
    )
    total_amount: Mapped[Decimal] = mapped_column(
        SaDecimal(14, 4), nullable=False, default=0.0000, index=True, comment="单据总额"
    )
    raw_ocr_text: Mapped[Optional[str]] = mapped_column(
        LONGTEXT, comment="PaddleOCR 物理还原原始文本"
    )
    llm_payload: Mapped[Optional[dict]] = mapped_column(
        JSON, comment="大模型结构化黄金 JSON（llm_payload）"
    )
    status: Mapped[str] = mapped_column(
        VARCHAR(20), nullable=False, default="pending", index=True,
        comment="pending | ocr_done | llm_done | audited | anomaly"
    )
    is_anomaly: Mapped[int] = mapped_column(
        TINYINT(1), nullable=False, default=0, comment="0=正常, 1=异常"
    )
    anomaly_type: Mapped[Optional[str]] = mapped_column(
        VARCHAR(64), comment="异常类型: amount_mismatch / has_invoice_no_goods / ..."
    )
    batch_id: Mapped[Optional[str]] = mapped_column(
        VARCHAR(64), index=True, comment="上传批次号"
    )
    image_path: Mapped[Optional[str]] = mapped_column(
        VARCHAR(512), comment="原始图片路径"
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(6), server_default=func.now(6), comment="创建时间"
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(6), server_default=func.now(6), onupdate=func.now(6), comment="更新时间"
    )
