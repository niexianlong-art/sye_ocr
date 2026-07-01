"""
LLM Prompt 模板 — 宪法 3.3 强锁 JSON 管道

为财务/车间双场景提供结构化提示词，确保输出对齐 Schema 契约。
"""
import json
from app.schemas.llm_payload import get_schema, get_schema_name


def build_llm_prompt(
    raw_text: str,
    dept_id: str,
    include_schema: bool = True,
    include_examples: bool = True,
) -> tuple[str, str]:
    """
    构建 LLM 系统提示词 + 用户提示词。

    Args:
        raw_text: OCR 原文本
        dept_id: 部门 FIN/WS
        include_schema: 是否将 JSON Schema 注入提示词
        include_examples: 是否注入纠错示例

    Returns:
        (system_prompt, user_prompt)
    """
    schema = get_schema(dept_id)
    schema_name = get_schema_name(dept_id)

    # 系统提示词
    system_parts = [
        f"你是一个企业级{schema_name}结构化提取引擎。",
        "请严格从用户提供的原始 OCR 文本中提取字段并输出 JSON。",
        "",
        "## 规则",
        "1. 只输出 JSON，不要包含 markdown 代码块标记。",
        '2. 输出必须符合下面定义的 JSON Schema。',
        "3. 所有金额、数量保持数字类型（非字符串）。",
        "4. 日期统一格式为 YYYY-MM-DD。",
        "5. 如果识别到明显的 OCR 手写识别错误（如 4O4O → 4040），将其记录到 corrected_fields。",
        "6. 如果发现金额/数量异常、手写批注涂改、印章覆盖，请记录到 anomaly_flags。",
    ]

    if include_schema:
        system_parts.extend([
            "",
            "## JSON Schema",
            f"```json",
            json.dumps(schema, ensure_ascii=False, indent=2),
            f"```",
        ])

    if include_examples:
        system_parts.extend([
            "",
            "## 纠错示例",
            '- OCR: "SKU-4O4O-TH" → 修正: "SKU-4040-TH" (O→0 手写体混淆)',
            '- OCR: "r单号: 88456712" → 修正: "invoice_no: 88456712" (部首模糊)',
            '- OCR: "\\u91d1\\u989d: 41,660.00" → 确认: 41660.00 (千分位转数字)',
        ])

    system_prompt = "\n".join(system_parts)

    # 用户提示词 — 包含原始文本
    user_prompt = f"请提取以下 OCR 原始文本的结构化数据：\n\n```\n{raw_text}\n```"

    return system_prompt, user_prompt


def validate_llm_output(output: dict, dept_id: str) -> list[str]:
    """
    对 LLM 输出做快速合理性校验。

    Returns:
        校验失败的消息列表（空 = 全部通过）
    """
    errors: list[str] = []
    schema = get_schema(dept_id)
    required = schema.get("required", [])

    for field in required:
        if field not in output or output[field] is None:
            errors.append(f"缺少必需字段: {field}")

    if "total_amount" in output:
        try:
            amount = float(output["total_amount"])
            if amount < 0:
                errors.append("total_amount 不可为负数")
        except (TypeError, ValueError):
            errors.append("total_amount 不是有效的数字")

    return errors
