"""
上传 API — 宪法 4.1 流式切片 + DebugLevel 策略路由
"""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request

from app.schemas.audit import (
    BatchStatusResponse,
    DebugLevel,
    MockUploadRequest,
    MockUploadResponse,
    UploadCompleteResponse,
    UploadInitRequest,
    UploadInitResponse,
)
from app.services.audit_service import process_audit_batch

router = APIRouter()


@router.post("/upload/mock", response_model=MockUploadResponse)
async def mock_upload(body: MockUploadRequest):
    """
    调试/路演专用上传端点 — 根据 debug_level 执行不同策略:

    - PURE_MOCK: 纯本地伪造数据，不入库
    - SEMI_MOCK: 跳过 OCR → 预设涂改发票文本 → 云端 LLM API JSON 注入
    - FULL_PROD: 全真实流水线（对接 P2 后启用）
    """
    result = await process_audit_batch(
        dept_id=body.dept_id,
        debug_level=body.debug_level,
        count=body.count,
    )
    return result


@router.post("/upload/init", response_model=UploadInitResponse)
async def upload_init(body: UploadInitRequest):
    """初始化上传批次（FULL_PROD 模式使用）"""
    batch_id = f"batch_{uuid.uuid4().hex[:8]}"
    total_chunks = (len(body.filenames) + 19) // 20  # ceil division
    return UploadInitResponse(
        batch_id=batch_id,
        chunk_size=20,
        total_chunks=total_chunks,
        debug_level=body.debug_level,
    )


@router.post("/upload/complete", response_model=UploadCompleteResponse)
async def upload_complete(batch_id: str = Query(...)):
    """完成批次上传，触发异步处理"""
    return UploadCompleteResponse(
        batch_id=batch_id,
        status="processing",
        total_records=0,
    )


@router.get("/upload/batch/{batch_id}/status", response_model=BatchStatusResponse)
async def batch_status(batch_id: str):
    """查询批次处理进度"""
    return BatchStatusResponse(
        batch_id=batch_id,
        total=0,
        debug_level=DebugLevel.FULL_PROD,
    )
