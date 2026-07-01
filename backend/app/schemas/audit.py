"""
审计数据 Schema — 宪法 3.1 / 3.3

DebugLevel 策略路由枚举:
- PURE_MOCK: 纯本地伪造，跳过所有真实处理
- SEMI_MOCK: 绕过 OCR，用预设文本调用公有云 LLM API
- FULL_PROD: 全真实流水线
"""
from enum import Enum
from typing import Optional
from decimal import Decimal
from datetime import datetime

from pydantic import BaseModel, Field


class DebugLevel(str, Enum):
    PURE_MOCK = "PURE_MOCK"
    SEMI_MOCK = "SEMI_MOCK"
    FULL_PROD = "FULL_PROD"


# ─── 上传请求 ───

class UploadInitRequest(BaseModel):
    dept_id: str = Field(..., pattern="^(FIN|WS)$", description="部门: FIN=财务, WS=车间")
    filenames: list[str] = Field(..., min_length=1, max_length=2000)
    debug_level: DebugLevel = Field(default=DebugLevel.FULL_PROD)


class UploadInitResponse(BaseModel):
    batch_id: str
    chunk_size: int = 20  # 宪法 4.1
    total_chunks: int
    debug_level: DebugLevel


class UploadChunkResponse(BaseModel):
    batch_id: str
    chunk_index: int
    accepted: int
    record_ids: list[int]


class UploadCompleteResponse(BaseModel):
    batch_id: str
    status: str
    total_records: int


class BatchStatusResponse(BaseModel):
    batch_id: str
    total: int
    ocr_done: int = 0
    llm_done: int = 0
    audited: int = 0
    anomaly_count: int = 0
    debug_level: DebugLevel


# ─── 审计记录 ───

class AuditRecordResponse(BaseModel):
    record_id: int
    dept_id: str
    operator: str
    associated_no: Optional[str] = None
    total_amount: Decimal
    raw_ocr_text: Optional[str] = None
    llm_payload: Optional[dict] = None
    status: str
    is_anomaly: bool
    anomaly_type: Optional[str] = None
    batch_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AuditRecordUpdateRequest(BaseModel):
    """宪法 2.4: Enter 键触发的字段级更新"""
    field: str = Field(..., description="JSON Path，如 llm_payload.items[0].amount")
    value: object


class AuditRecordUpdateResponse(BaseModel):
    record_id: int
    status: str
    is_anomaly: bool


# ─── 模拟/半模拟专用 ───

class MockUploadRequest(BaseModel):
    """PURE_MOCK / SEMI_MOCK 模式下的一键模拟请求"""
    dept_id: str = Field(..., pattern="^(FIN|WS)$")
    debug_level: DebugLevel
    count: int = Field(default=5, ge=1, le=50, description="模拟生成记录数")


class MockUploadResponse(BaseModel):
    batch_id: str
    records: list[AuditRecordResponse]
    debug_level: DebugLevel
    llm_latency_ms: Optional[int] = None  # SEMI_MOCK 模式记录 LLM 延迟
