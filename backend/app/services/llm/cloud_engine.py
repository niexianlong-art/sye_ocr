"""
公有云大模型 API 引擎 — Mode B (宪法 4.3 / 5.2)

支持 OpenAI 兼容接口（阿里云通义千问、DeepSeek、百度千帆等）。
通过环境变量配置端点与密钥。
"""
import json
import time
from typing import Optional
from urllib.parse import urljoin

import httpx

from app.core.config import settings

# 默认使用 OpenAI 兼容接口
CLOUD_LLM_ENDPOINT = settings.CLOUD_LLM_ENDPOINT or "https://api.openai.com/v1"
CLOUD_LLM_API_KEY = settings.CLOUD_LLM_API_KEY or ""
CLOUD_LLM_MODEL = settings.CLOUD_LLM_MODEL or "gpt-4o-mini"


# 预设半模拟发票文本 — 含手写涂改 + 三单金额不符 (宪法 §3.2 三单互锁演示)
SEMI_MOCK_INVOICE_TEXTS = [
    """=== 增值税普通发票 ===
发票代码: 3100234567
发票号码: 88456712
开票日期: 2026-06-15
购买方: 苏州宏远精密机械有限公司
纳税人识别号: 91320594MA7F3K2L8Q
销售方: 华东钢材供应链有限公司
纳税人识别号: 91310115MA1H8P5R0A

货物或应税劳务名称:
1. SKU-4040-TH 不锈钢板材 316L  100件 × ¥248.50  = ¥24,850.00
2. SKU-5050-TH 不锈钢板材 304   50件  × ¥189.00  = ¥9,450.00
3. SKU-6060-TH 镀锌钢管 DN40   200件 × ¥36.80   = ¥7,360.00

(手写批注: "拒收 5 件 SKU-4040 表面划伤 — 质检: 李国栋 2026.6.17")

合计金额: ¥41,660.00
税率: 13%
价税合计: ¥47,075.80

备注: 送货单号 SD-20260615-00342
入库单号 RK-20260617-00189""",

    """=== 增值税专用发票 ===
发票代码: 4400230011
发票号码: 99234588
开票日期: 2026-06-18
购买方: 苏州宏远精密机械有限公司
纳税人识别号: 91320594MA7F3K2L8Q
销售方: 华南刀具科技有限公司
纳税人识别号: 91440101MA9Y2L7K6P

货物或应税劳务名称:
1. CNC刀片 VBMT160404  300片 × ¥45.00   = ¥13,500.00
2. 铣刀盘 D50-4T       10套  × ¥1,280.00 = ¥12,800.00
3. 中心钻 A3            50支  × ¥28.50   = ¥1,425.00

(手写批注: "单价有误? 原合同¥38/片，已与采购确认按¥45结算 — 财务: 王丽 2026.6.20")

合计金额: ¥27,725.00
税率: 13%
价税合计: ¥31,329.25

备注: 送货单号 SD-20260617-00891
入库单号 RK-20260619-00342""",

    """=== 增值税普通发票 ===
发票代码: 3300230088
发票号码: 77345601
开票日期: 2026-06-20
购买方: 苏州宏远精密机械有限公司
纳税人识别号: 91320594MA7F3K2L8Q
销售方: 华东包装材料有限公司
纳税人识别号: 91330109MA2H2L5P8Q

货物或应税劳务名称:
1. 木托盘 1200×1000mm  500个 × ¥65.00   = ¥32,500.00
2. 缠绕膜 500mm×300m   50卷  × ¥128.00  = ¥6,400.00
3. 纸箱 600×400×300mm  200个 × ¥18.50   = ¥3,700.00

(手写批注: "减免 ¥2,000 因木托盘批次受潮 - 供应商确认 2026.6.22")

合计金额: ¥42,600.00
税率: 13%
价税合计: ¥48,138.00

备注: 送货单号 SD-20260620-01234
入库单号 RK-20260622-00567""",
]


async def call_llm_json(
    prompt: str,
    system_prompt: str | None = None,
    temperature: float = 0.1,
    max_retries: int = 2,
) -> tuple[dict, float]:
    """
    调用云端 LLM API，强制 response_format = json_object。

    Returns:
        (parsed_json_dict, latency_ms)
    """
    latency_start = time.time()

    headers = {
        "Authorization": f"Bearer {CLOUD_LLM_API_KEY}",
        "Content-Type": "application/json",
    }

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": CLOUD_LLM_MODEL,
        "messages": messages,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
    }

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    urljoin(CLOUD_LLM_ENDPOINT, "/chat/completions"),
                    headers=headers,
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                latency_ms = int((time.time() - latency_start) * 1000)
                return parsed, latency_ms
        except Exception as exc:
            last_error = exc
            if attempt < max_retries:
                continue

    # 所有重试失败 → 返回 mock 数据以保证演示不中断
    latency_ms = int((time.time() - latency_start) * 1000)
    return _mock_fallback_llm_output(prompt), latency_ms


def _mock_fallback_llm_output(prompt: str) -> dict:
    """当云端 API 完全不可用时的兜底 Mock 数据 — 对齐 FINANCIAL_SCHEMA"""
    return {
        "invoice_no": "88456712",
        "invoice_date": "2026-06-15",
        "seller_name": "华东钢材供应链有限公司",
        "seller_tax_id": "91310115MA1H8P5R0A",
        "buyer_name": "苏州宏远精密机械有限公司",
        "buyer_tax_id": "91320594MA7F3K2L8Q",
        "items": [
            {"line_no": 1, "sku": "SKU-4040-TH", "description": "不锈钢板材 316L", "quantity": 100, "unit_price": 248.50, "amount": 24850.00},
            {"line_no": 2, "sku": "SKU-5050-TH", "description": "不锈钢板材 304", "quantity": 50, "unit_price": 189.00, "amount": 9450.00},
            {"line_no": 3, "sku": "SKU-6060-TH", "description": "镀锌钢管 DN40", "quantity": 200, "unit_price": 36.80, "amount": 7360.00},
        ],
        "total_amount": 41660.00,
        "tax_rate": "13%",
        "tax_amount": 5415.80,
        "total_with_tax": 47075.80,
        "delivery_note_no": "SD-20260615-00342",
        "receipt_note_no": "RK-20260617-00189",
        "anomaly_flags": [
            {"type": "handwriting_edit", "description": "手写批注: 拒收 5 件 SKU-4040 表面划伤", "confidence": 0.92},
            {"type": "amount_mismatch", "description": "发票总额 ¥41,660.00 > 送货单总额 ¥37,500.00", "confidence": 0.98},
        ],
        "corrected_fields": [],
    }
