"""init_smart_audit_records

Revision ID: 001
Revises:
Create Date: 2026-07-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.mysql import JSON, LONGTEXT, TINYINT, VARCHAR

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "smart_audit_records",
        sa.Column("record_id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("dept_id", VARCHAR(10), nullable=False, comment="部门标签: FIN=财务, WS=车间"),
        sa.Column("operator", VARCHAR(50), nullable=False, server_default="操作员: 聂文龙", comment="当前登录人"),
        sa.Column("associated_no", VARCHAR(64), nullable=True, index=True, comment="核心关联单号"),
        sa.Column("total_amount", sa.DECIMAL(14, 4), nullable=False, server_default="0.0000", index=True, comment="单据总额"),
        sa.Column("raw_ocr_text", LONGTEXT, nullable=True, comment="PaddleOCR原始文本"),
        sa.Column("llm_payload", JSON, nullable=True, comment="大模型结构化黄金JSON"),
        sa.Column("status", VARCHAR(20), nullable=False, server_default="pending", index=True, comment="pending|ocr_done|llm_done|audited|anomaly"),
        sa.Column("is_anomaly", TINYINT(1), nullable=False, server_default="0", comment="0=正常, 1=异常"),
        sa.Column("anomaly_type", VARCHAR(64), nullable=True, comment="异常类型"),
        sa.Column("batch_id", VARCHAR(64), nullable=True, index=True, comment="上传批次号"),
        sa.Column("image_path", VARCHAR(512), nullable=True, comment="原始图片路径"),
        sa.Column("created_at", sa.DateTime(6), server_default=sa.func.now(6), comment="创建时间"),
        sa.Column("updated_at", sa.DateTime(6), server_default=sa.func.now(6), onupdate=sa.func.now(6), comment="更新时间"),
        sa.PrimaryKeyConstraint("record_id"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
    )
    op.create_index("idx_dept_id", "smart_audit_records", ["dept_id"])
    op.create_index("idx_associated_no", "smart_audit_records", ["associated_no"])
    op.create_index("idx_total_amount", "smart_audit_records", ["total_amount"])
    op.create_index("idx_batch_id", "smart_audit_records", ["batch_id"])
    op.create_index("idx_status", "smart_audit_records", ["status"])

    op.create_table(
        "vendor_layout_templates",
        sa.Column("template_id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("vendor_name", VARCHAR(200), nullable=False, comment="供应商名称"),
        sa.Column("feature_hash", VARCHAR(64), nullable=False, comment="特征哈希"),
        sa.Column("dept_id", VARCHAR(10), nullable=False, comment="部门标签"),
        sa.Column("layout_json", JSON, nullable=False, comment="坐标映射关系"),
        sa.Column("match_count", sa.BigInteger(), nullable=False, server_default="0", comment="累计匹配次数"),
        sa.Column("hit_rate", sa.DECIMAL(5, 4), nullable=False, server_default="0.0000", comment="命中率"),
        sa.Column("created_at", sa.DateTime(6), server_default=sa.func.now(6)),
        sa.Column("updated_at", sa.DateTime(6), server_default=sa.func.now(6), onupdate=sa.func.now(6)),
        sa.PrimaryKeyConstraint("template_id"),
        sa.UniqueConstraint("feature_hash", "dept_id", name="uq_feature_hash_dept"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
    )
    op.create_index("idx_feature_hash", "vendor_layout_templates", ["feature_hash"])


def downgrade() -> None:
    op.drop_table("vendor_layout_templates")
    op.drop_table("smart_audit_records")
