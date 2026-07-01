"""
LLM 输出 JSON Schema 定义 — 宪法 3.3 强锁契约

双 Schema 体系:
- FINANCIAL_SCHEMA: 财务发票三单对账
- WORKSHOP_SCHEMA: 车间手写工时/流转单

每个 Schema 含 JSON Schema (draft-07) 格式定义 + prompt 模板。
"""
from typing import Any

# ═══════════════════════════════════════════════
# 财务发票 Schema (三单互锁)
# ═══════════════════════════════════════════════

FINANCIAL_SCHEMA: dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "invoice_no": {
            "type": "string",
            "description": "发票号码",
            "pattern": "^[A-Z0-9\\-]{6,32}$",
        },
        "invoice_date": {
            "type": "string",
            "description": "开票日期",
            "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
        },
        "seller_name": {
            "type": "string",
            "description": "销售方名称",
            "maxLength": 200,
        },
        "seller_tax_id": {
            "type": "string",
            "description": "销售方纳税人识别号",
            "maxLength": 30,
        },
        "buyer_name": {
            "type": "string",
            "description": "购买方名称",
            "maxLength": 200,
        },
        "buyer_tax_id": {
            "type": "string",
            "description": "购买方纳税人识别号",
            "maxLength": 30,
        },
        "items": {
            "type": "array",
            "description": "货物或应税劳务明细行",
            "items": {
                "type": "object",
                "properties": {
                    "line_no": {"type": "integer", "minimum": 1},
                    "sku": {"type": "string", "description": "物料编码"},
                    "description": {"type": "string", "description": "品名规格"},
                    "quantity": {"type": "number", "minimum": 0},
                    "unit_price": {"type": "number", "minimum": 0},
                    "amount": {"type": "number", "minimum": 0},
                },
                "required": ["line_no", "sku", "description", "quantity", "unit_price", "amount"],
            },
            "minItems": 1,
        },
        "total_amount": {
            "type": "number",
            "description": "发票不含税总金额",
            "minimum": 0,
        },
        "tax_rate": {
            "type": "string",
            "description": "税率，如 13%、6%",
            "pattern": "^\\d{1,3}%$",
        },
        "tax_amount": {
            "type": "number",
            "description": "税额",
            "minimum": 0,
        },
        "total_with_tax": {
            "type": "number",
            "description": "价税合计",
            "minimum": 0,
        },
        "delivery_note_no": {
            "type": "string",
            "description": "关联送货单号",
        },
        "receipt_note_no": {
            "type": "string",
            "description": "关联入库单号",
        },
        "corrected_fields": {
            "type": "array",
            "description": "手写纠错或OCR修正记录",
            "items": {
                "type": "object",
                "properties": {
                    "field": {"type": "string", "description": "纠错字段名"},
                    "original": {"type": "string", "description": "原始OCR值"},
                    "corrected": {"type": "string", "description": "修正后的值"},
                    "reason": {"type": "string", "description": "纠错原因（如：手写体/OCR识别错误/行业字典修正）"},
                },
                "required": ["field", "original", "corrected", "reason"],
            },
        },
        "anomaly_flags": {
            "type": "array",
            "description": "异常标记列表",
            "items": {
                "type": "object",
                "properties": {
                    "type": {
                        "type": "string",
                        "enum": [
                            "handwriting_edit",
                            "stamp_override",
                            "amount_mismatch",
                            "has_invoice_no_goods",
                            "unit_price_anomaly",
                            "quantity_anomaly",
                        ],
                        "description": "异常类型",
                    },
                    "description": {"type": "string", "description": "异常描述"},
                    "confidence": {
                        "type": "number",
                        "minimum": 0,
                        "maximum": 1,
                        "description": "置信度 0-1",
                    },
                },
                "required": ["type", "description", "confidence"],
            },
        },
    },
    "required": [
        "invoice_no",
        "invoice_date",
        "seller_name",
        "buyer_name",
        "items",
        "total_amount",
        "total_with_tax",
    ],
}


# ═══════════════════════════════════════════════
# 车间手写单 Schema
# ═══════════════════════════════════════════════

WORKSHOP_SCHEMA: dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "workshop_order_no": {
            "type": "string",
            "description": "车间工单号 / 流转单号",
        },
        "report_date": {
            "type": "string",
            "description": "填报日期",
            "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
        },
        "worker_name": {
            "type": "string",
            "description": "操作工姓名（手写识别）",
        },
        "workstation": {
            "type": "string",
            "description": "工位 / 机台编号",
        },
        "tasks": {
            "type": "array",
            "description": "工时/工序明细",
            "items": {
                "type": "object",
                "properties": {
                    "line_no": {"type": "integer", "minimum": 1},
                    "process_name": {"type": "string", "description": "工序名称"},
                    "product_sku": {"type": "string", "description": "加工物料编码"},
                    "quantity": {"type": "number", "minimum": 0},
                    "qualified_qty": {"type": "number", "minimum": 0, "description": "合格数"},
                    "defect_qty": {"type": "number", "minimum": 0, "description": "不合格数"},
                    "hours": {"type": "number", "minimum": 0, "description": "工时"},
                },
                "required": ["line_no", "process_name", "quantity", "hours"],
            },
            "minItems": 1,
        },
        "total_hours": {
            "type": "number",
            "description": "总工时",
            "minimum": 0,
        },
        "corrected_fields": {
            "type": "array",
            "description": "手写体OCR纠错记录",
            "items": {
                "type": "object",
                "properties": {
                    "field": {"type": "string"},
                    "original": {"type": "string"},
                    "corrected": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["field", "original", "corrected", "reason"],
            },
        },
        "anomaly_flags": {
            "type": "array",
            "description": "异常标记",
            "items": {
                "type": "object",
                "properties": {
                    "type": {
                        "type": "string",
                        "enum": [
                            "handwriting_edit",
                            "quantity_mismatch",
                            "hours_anomaly",
                        ],
                    },
                    "description": {"type": "string"},
                    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                },
                "required": ["type", "description", "confidence"],
            },
        },
    },
    "required": [
        "workshop_order_no",
        "report_date",
        "worker_name",
        "tasks",
        "total_hours",
    ],
}


# ═══════════════════════════════════════════════
# Schema 路由表
# ═══════════════════════════════════════════════

SCHEMA_MAP: dict[str, dict[str, Any]] = {
    "FIN": FINANCIAL_SCHEMA,
    "WS": WORKSHOP_SCHEMA,
}

SCHEMA_NAME_MAP: dict[str, str] = {
    "FIN": "财务发票三单对账",
    "WS": "车间手写工时单",
}


def get_schema(dept_id: str) -> dict[str, Any]:
    """根据部门返回对应 Schema。"""
    schema = SCHEMA_MAP.get(dept_id)
    if schema is None:
        raise ValueError(f"Unknown dept_id: {dept_id}, expected FIN or WS")
    return schema


def get_schema_name(dept_id: str) -> str:
    return SCHEMA_NAME_MAP.get(dept_id, "通用单据")
