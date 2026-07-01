"""
审计策略路由服务 — 宪法 3.3 / 4.1 / 4.3

根据 debug_level 选择处理管线:
- PURE_MOCK:  纯本地伪造 → 不入库，直接返回
- SEMI_MOCK:  绕过OCR → 预设涂改发票文本 → 结构化提取(llm_payload)
- FULL_PROD:  全真实流水线 (P2 骨架)
"""
import hashlib
import json
import random
import time
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from app.schemas.audit import (
    AuditRecordResponse,
    DebugLevel,
    MockUploadResponse,
)
from app.services.llm.cloud_engine import SEMI_MOCK_INVOICE_TEXTS
from app.services.llm.structured_output import structured_extract


# ─── 策略路由入口 ───

async def process_audit_batch(
    dept_id: str,
    debug_level: DebugLevel,
    count: int = 5,
    filenames: list[str] | None = None,
) -> MockUploadResponse:
    """
    DebugLevel 策略路由总入口。

    PURE_MOCK → _handle_pure_mock
    SEMI_MOCK → _handle_semi_mock
    FULL_PROD → _handle_full_prod (骨架)
    """
    route_map = {
        DebugLevel.PURE_MOCK: _handle_pure_mock,
        DebugLevel.SEMI_MOCK: _handle_semi_mock,
        DebugLevel.FULL_PROD: _handle_full_prod,
    }
    handler = route_map[debug_level]
    return await handler(dept_id=dept_id, count=count, filenames=filenames)


# ─── PURE_MOCK: 纯本地伪造 ───

async def _handle_pure_mock(
    dept_id: str,
    count: int,
    filenames: list[str] | None = None,
) -> MockUploadResponse:
    batch_id = f"mock_{uuid.uuid4().hex[:8]}"
    records = []

    for i in range(count):
        invoice_no = f"{random.choice(['884','992','773'])}{random.randint(10000,99999)}"
        amount = round(random.uniform(1000.0, 50000.0), 2)

        # 50% 概率带异常
        is_anomaly = random.random() < 0.5
        anomaly_type = None
        if is_anomaly:
            anomaly_type = random.choice(["amount_mismatch", "handwriting_edit", "stamp_override"])

        records.append(AuditRecordResponse(
            record_id=10000 + i,
            dept_id=dept_id,
            operator="操作员: 聂文龙",
            associated_no=f"SD-202606-{random.randint(10000,99999)}",
            total_amount=Decimal(str(amount)),
            raw_ocr_text=f"[MOCK] 模拟发票 #{invoice_no} — 纯伪造数据",
            llm_payload={
                "invoice_no": invoice_no,
                "total_amount": amount,
                "items": [
                    {"line_no": 1, "sku": f"SKU-MOCK-{i}", "description": "模拟物料", "quantity": random.randint(1,100), "amount": amount},
                ],
                "anomaly_flags": [{"type": anomaly_type, "description": f"模拟异常: {anomaly_type}", "confidence": 0.95}] if is_anomaly else [],
            },
            status="audited",
            is_anomaly=is_anomaly,
            anomaly_type=anomaly_type,
            batch_id=batch_id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        ))

    return MockUploadResponse(
        batch_id=batch_id,
        records=records,
        debug_level=DebugLevel.PURE_MOCK,
        llm_latency_ms=0,
    )


# ─── SEMI_MOCK: 绕过 OCR → 预设文本 → 结构化提取 (宪法 3.3) ───

async def _handle_semi_mock(
    dept_id: str,
    count: int,
    filenames: list[str] | None = None,
) -> MockUploadResponse:
    """
    SEMI_MOCK 策略流水线 — 宪法 3.3 强锁:

    1. 取预设 N 条"含手写涂改、三单金额不符"发票文本
    2. 跳过 PaddleOCR
    3. 调用 structured_extract (含 Schema 提示词 + Cloud API + 校验)
    4. 将结果注入 llm_payload
    5. 返回含 validation_errors 的结果
    """
    batch_id = f"semi_mock_{uuid.uuid4().hex[:8]}"
    records = []
    total_latency = 0
    total_errors = 0

    texts_pool = SEMI_MOCK_INVOICE_TEXTS
    selected_texts = random.sample(texts_pool, min(count, len(texts_pool)))

    # 如果 count > 预设文本数，循环复用
    while len(selected_texts) < count:
        selected_texts.append(random.choice(texts_pool))

    for i, raw_text in enumerate(selected_texts[:count]):
        # 宪法 3.3: 结构化提取 (含 Schema 提示词注入 + Cloud API + 校验)
        llm_result, latency_ms, errors = await structured_extract(
            raw_text=raw_text,
            dept_id=dept_id,
            engine="cloud",
        )
        total_latency += latency_ms
        total_errors += len(errors)

        # 从 LLM 结果中提取结构化字段
        invoice_no = llm_result.get("invoice_no", f"LLM-{random.randint(10000,99999)}")
        total_amount = Decimal(str(llm_result.get("total_amount", 0)))
        anomaly_flags = llm_result.get("anomaly_flags", [])

        # 附加校验结果到 llm_payload
        llm_payload = dict(llm_result)
        if errors:
            llm_payload["_validation_errors"] = errors

        # 从预设文本中提取单号用于 associated_no
        associated_no = _extract_delivery_no(raw_text)

        records.append(AuditRecordResponse(
            record_id=20000 + i,
            dept_id=dept_id,
            operator="操作员: 聂文龙",
            associated_no=associated_no,
            total_amount=total_amount,
            raw_ocr_text=raw_text,
            llm_payload=llm_payload,
            status="llm_done",
            is_anomaly=len(anomaly_flags) > 0,
            anomaly_type=anomaly_flags[0]["type"] if anomaly_flags else None,
            batch_id=batch_id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        ))

    avg_latency = total_latency // len(records) if records else 0

    return MockUploadResponse(
        batch_id=batch_id,
        records=records,
        debug_level=DebugLevel.SEMI_MOCK,
        llm_latency_ms=avg_latency,
    )


# ─── FULL_PROD: 全真实流水线（骨架，P2+P3 完成后对接）───

async def _handle_full_prod(
    dept_id: str,
    count: int,
    filenames: list[str] | None = None,
) -> MockUploadResponse:
    """
    FULL_PROD 完整流水线:
    1. 前端 20 张/批切片上传 (useChunkedUpload)
    2. PaddleOCR 拉直去噪 → 识别 (P1 后半段)
    3. 特征哈希模板匹配 (P4)
    4. 双擎路由 → LLM 结构化 (P2 + P5)
    5. 三单互锁引擎 (P6)

    目前返回占位信息。
    """
    batch_id = f"prod_{uuid.uuid4().hex[:8]}"
    records = []

    for i in range(count):
        records.append(AuditRecordResponse(
            record_id=30000 + i,
            dept_id=dept_id,
            operator="操作员: 聂文龙",
            associated_no=None,
            total_amount=Decimal("0.0000"),
            raw_ocr_text=None,
            llm_payload=None,
            status="pending",
            is_anomaly=False,
            anomaly_type=None,
            batch_id=batch_id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        ))

    return MockUploadResponse(
        batch_id=batch_id,
        records=records,
        debug_level=DebugLevel.FULL_PROD,
    )


def _extract_delivery_no(text: str) -> str:
    """从预设文本中提取送货单号"""
    for line in text.split("\n"):
        if "送货单号" in line:
            return line.split("送货单号")[-1].strip()
    return f"SD-{random.randint(100000,999999)}"
