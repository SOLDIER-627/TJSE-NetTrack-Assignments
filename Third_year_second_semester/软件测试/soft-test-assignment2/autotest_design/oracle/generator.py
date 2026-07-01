"""
FR 5.0 — 测试预言生成：LLM 优先，规则回退。

LLM 预言：为每个用例合成可验证的具体 expected（需配置 LLM）。
规则预言：LLM 不可用、失败或输出仍过于泛化时回退；亦可保留黑盒阶段已生成的 expected。
"""

from __future__ import annotations

import re
from typing import Optional

from autotest_design.llm.config import LLMConfig
from autotest_design.models.requirements_model import StructuredRequirement
from autotest_design.models.testcase_model import BlackBoxCase

# 过于泛化、不可作为终态 oracle 的表述（规则默认句与常见 LLM 套话）
_VAGUE_ORACLE_PHRASES: tuple[str, ...] = (
    "系统根据",
    "验证系统在边界附近的行为",
    "按条件组合逐一核对系统响应",
    "每种条件组合的实际结果应与预期列一致",
    "预期系统按业务规则处理",
    "可能通过或拒绝",
    "系统正常处理",
    "系统正常响应",
)


def _is_vague_oracle(text: str | None) -> bool:
    """Return True if expected text is empty or too generic to use as final oracle."""
    if not text or not str(text).strip():
        return True
    normalized = str(text).strip()
    return any(phrase in normalized for phrase in _VAGUE_ORACLE_PHRASES)


def _extract_length_bounds(req_text: str) -> tuple[int, int] | None:
    """从需求文本中提取长度边界。"""
    m = re.search(r"(\d+)\s*[–\-~～至到]\s*(\d+)", req_text)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def _extract_fail_threshold(req_text: str) -> int | None:
    """从需求文本中提取失败次数阈值。"""
    m = re.search(r"(\d+)\s*次.*失败|失败.*(\d+)\s*次", req_text)
    if m:
        return int(m.group(1) or m.group(2))
    return None


def _synthesize_rule_oracle(
    case: BlackBoxCase,
    structured: list[StructuredRequirement],
) -> str:
    """规则预言：根据 technique 和 test_data 推断预期结果。"""
    technique = case.technique
    test_data = case.test_data or {}
    title = case.title.lower()

    # 找到关联的需求
    related_reqs = [
        s for s in structured
        if s.id in (case.traces_to_requirement_ids or [])
    ]
    req_text = " ".join(r.text for r in related_reqs) if related_reqs else ""

    # 等价类划分
    if technique == "equivalence_partitioning":
        # 有效等价类
        if any(kw in title for kw in ["有效", "合法", "正常", "成功"]):
            return "认证流程继续，系统返回成功响应或进入已登录态"
        # 无效等价类
        if any(kw in title for kw in ["无效", "非法", "异常", "错误", "失败"]):
            return "系统拒绝请求，返回明确的错误提示（格式错误/长度不符/非法字符）"
        # 空值
        if test_data.get("username") == "" or test_data.get("password") == "":
            return "系统提示必填字段不能为空"
        # 默认
        return "系统根据输入有效性返回对应响应"

    # 边界值分析
    if technique == "boundary_value_analysis":
        bounds = _extract_length_bounds(req_text)
        if bounds:
            lo, hi = bounds
            # 按标题/字段选择被测值：密码边界 vs 用户名边界
            field_key = "password"
            if "用户名" in case.title or (
                "username" in test_data and "password" not in case.title
                and "密码" not in case.title
            ):
                field_key = "username"
            value = test_data.get(field_key, "")
            if isinstance(value, str) and value:
                length = len(value)
                label = "密码" if field_key == "password" else "用户名"
                if length < lo:
                    return f"长度校验失败：{label}长度不足 {lo} 个字符"
                if length > hi:
                    return f"长度校验失败：{label}长度超过 {hi} 个字符"
                return f"长度校验通过，进入认证流程"

        # 失败次数边界
        fail_threshold = _extract_fail_threshold(req_text)
        if fail_threshold:
            fail_count = test_data.get("fail_count") or test_data.get("wrong_attempts")
            if fail_count is not None:
                try:
                    count = int(fail_count)
                    if count >= fail_threshold:
                        return f"账户锁定生效，拒绝登录，需等待解锁"
                    else:
                        return f"未达锁定阈值，可继续尝试登录"
                except (TypeError, ValueError):
                    pass

        # 时间边界
        idle_seconds = test_data.get("idle_seconds") or test_data.get("idle_simulation_seconds")
        if idle_seconds is not None:
            try:
                secs = int(idle_seconds)
                minutes = secs // 60
                if "超时" in title or "失效" in title or secs > 1800:
                    return "会话已超时，需重新认证"
                else:
                    return "会话仍有效，可正常访问受保护资源"
            except (TypeError, ValueError):
                pass

        # 默认边界值预言
        if "最小" in title or "下界" in title or "减1" in title:
            return "边界值测试：预期系统按业务规则处理（可能通过或拒绝）"
        if "最大" in title or "上界" in title:
            return "边界值测试：预期系统按业务规则处理（可能通过或拒绝）"
        return "边界值测试：验证系统在边界附近的行为"

    # 决策表
    if technique == "decision_table":
        # 检查 test_data.rows
        rows = test_data.get("rows", [])
        if rows and isinstance(rows, list):
            # 返回决策表验证说明
            return "决策表验证：每种条件组合的实际结果应与预期列一致"
        return "决策表验证：按条件组合逐一核对系统响应"

    # 默认
    return "系统根据输入和业务规则返回相应响应"


def synthesize_oracle(
    case: BlackBoxCase,
    structured: list[StructuredRequirement],
    llm_config: Optional[LLMConfig] = None,
) -> str:
    """FR 5.0: 合成测试预言。LLM 优先；失败或泛化时保留黑盒 expected，再回退规则。"""
    rule_oracle = _synthesize_rule_oracle(case, structured)
    blackbox_expected = (case.expected or "").strip()

    # 1) LLM 优先（已配置 API 时）
    if llm_config is not None:
        try:
            from autotest_design.oracle.llm_generator import synthesize_oracle_llm

            llm_oracle = synthesize_oracle_llm(case, structured, llm_config)
            if llm_oracle and not _is_vague_oracle(llm_oracle):
                return llm_oracle.strip()
        except Exception:
            pass

    # 2) 保留黑盒阶段已生成的具体 expected（避免被规则默认句覆盖）
    if blackbox_expected and not _is_vague_oracle(blackbox_expected):
        return blackbox_expected

    # 3) 规则回退
    if rule_oracle and not _is_vague_oracle(rule_oracle):
        return rule_oracle

    # 4) 仍有内容则返回（含泛化句，供审查页人工修订）
    return blackbox_expected or rule_oracle or ""


def synthesize_oracles(
    cases: list[BlackBoxCase],
    structured: list[StructuredRequirement],
    llm_config: Optional[LLMConfig] = None,
) -> list[BlackBoxCase]:
    """批量合成测试预言，更新每个用例的 expected 字段。"""
    updated: list[BlackBoxCase] = []
    for case in cases:
        oracle = synthesize_oracle(case, structured, llm_config)
        updated.append(BlackBoxCase(
            id=case.id,
            technique=case.technique,
            title=case.title,
            steps=case.steps,
            test_data=case.test_data,
            expected=oracle,
            traces_to_requirement_ids=case.traces_to_requirement_ids,
        ))
    return updated


def synthesize_oracle_stub(case: BlackBoxCase) -> str:
    """兼容旧入口。"""
    _ = case
    return "TODO: FR 5.0 根据需求与数据合成预期结果"
