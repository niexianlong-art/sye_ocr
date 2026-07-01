from fastapi import APIRouter

router = APIRouter()


@router.get("/audit/records")
async def list_records():
    """查询审计记录列表（分页+筛选）。"""
    pass


@router.get("/audit/records/{record_id}")
async def get_record(record_id: int):
    """获取单条审计记录详情。"""
    pass


@router.put("/audit/records/{record_id}")
async def update_record(record_id: int):
    """宪法 2.4: Enter 键触发的字段级更新核销。"""
    pass
