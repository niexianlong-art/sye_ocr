"""
结构化输出管道 — 宪法 3.3 强锁契约

策略:
1. 公有云 API: response_format={"type": "json_object"} + Schema 提示词注入
2. 本地模型: Outlines generate.json (Token 级掩码拦截) — 预留
3. 兜底校验: validate_llm_output 二次确认
"""
import json
import time
from typing import Any

from app.schemas.llm_payload import get_schema
from app.services.llm.prompts import build_llm_prompt, validate_llm_output


async def structured_extract(
    raw_text: str,
    dept_id: str,
    engine: str = "cloud",
) -> tuple[dict[str, Any], int, list[str]]:
    """
    结构化提取主入口。

    Args:
        raw_text: OCR 原始文本
        dept_id: 部门 FIN / WS
        engine: "cloud" (公有云API) | "local" (本地Outlines,待接入)

    Returns:
        (parsed_json, latency_ms, validation_errors)
    """
    if engine == "cloud":
        return await _cloud_extract(raw_text, dept_id)
    elif engine == "local":
        return await _local_extract(raw_text, dept_id)
    else:
        raise ValueError(f"Unknown engine: {engine}")


async def _cloud_extract(raw_text: str, dept_id: str) -> tuple[dict, int, list[str]]:
    """
    公有云 API 模式:
    1. 构建 System Prompt（含完整 JSON Schema 定义）
    2. 调用 response_format=json_object
    3. 校验输出
    """
    from app.services.llm.cloud_engine import call_llm_json

    system_prompt, user_prompt = build_llm_prompt(raw_text, dept_id)

    latency_start = time.time()
    result, latency_ms = await call_llm_json(
        prompt=user_prompt,
        system_prompt=system_prompt,
        temperature=0.05,
    )
    latency_ms = int((time.time() - latency_start) * 1000)

    # 校验
    errors = validate_llm_output(result, dept_id)

    return result, latency_ms, errors


async def _local_extract(raw_text: str, dept_id: str) -> tuple[dict, int, list[str]]:
    """
    本地模型模式 — 使用 Outlines generate.json (Token 级掩码)。

    宪法 3.3: 必须在 Token 生成层进行 Schema 掩码拦截，
    100% 确保大模型输出的明细字典完全对齐数据契约。

    使用方式 (Qwen 部署后取消注释):
    ```python
    import outlines

    # 加载本地模型 (Qwen2.5-14B-Instruct-INT4)
    model = outlines.models.transformers(
        "Qwen/Qwen2.5-14B-Instruct-INT4",
        device="cuda",
    )

    # 编译 JSON Schema → Token 掩码
    schema = get_schema(dept_id)
    generator = outlines.generate.json(model, schema)

    # 执行结构化生成 (Token 级拦截，零格式错误)
    system_prompt, user_prompt = build_llm_prompt(raw_text, dept_id)
    result = generator(system_prompt + "\\n" + user_prompt)
    errors = validate_llm_output(result, dept_id)
    return result, 0, errors
    ```
    """
    latency_ms = 0
    errors: list[str] = ["本地 Outlines 引擎尚未接入 (部署 Qwen 后启用)"]

    # 返回 mock 数据防止阻塞演示
    schema = get_schema(dept_id)
    mock = {
        "invoice_no": "MOCK-OUTLINES-PENDING",
        "note": "本地模型输出引擎尚未接入，使用兜底Mock。请部署 Qwen2.5-14B 后启用 Outlines。",
    }
    return mock, latency_ms, errors
