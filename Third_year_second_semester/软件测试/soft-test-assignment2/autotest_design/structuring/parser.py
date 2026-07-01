"""
FR 1.1 — 需求结构化：LLM 优先，正则回退。

LLM 模式：调用大模型从原始文本提取输入、数据范围、条件与预期动作。
规则模式：基于中英文关键词正则匹配，便于课堂演示与离线运行。
"""

from __future__ import annotations

import re
from typing import Optional

from autotest_design.llm.config import LLMConfig
from autotest_design.models.requirements_model import RawRequirement, StructuredRequirement

# --- 关键词映射（出现即视为相关输入域） ---
_INPUT_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"用户(?:名|账号)|账号|登录名|username", re.I), "username"),
    (re.compile(r"密码|口令|password", re.I), "password"),
    (re.compile(r"邮箱|电子邮件|e-?mail", re.I), "email"),
    (re.compile(r"验证码|captcha|二次验证", re.I), "captcha"),
    (re.compile(r"会话|session|令牌|token", re.I), "session"),
]

_LENGTH_RANGE = re.compile(
    r"(?:长度|字符数)?\s*(\d+)\s*[至到\-–~～]\s*(\d+)\s*(?:个)?(?:字符|位)?"
)
_SIMPLE_RANGE = re.compile(r"(\d+)\s*[–\-~～]\s*(\d+)")
_COUNT_TIMES = re.compile(r"(\d+)\s*次")
_MINUTES = re.compile(r"(\d+)\s*分钟")


def _detect_inputs(text: str) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for pat, label in _INPUT_PATTERNS:
        if pat.search(text) and label not in seen:
            seen.add(label)
            out.append(label)
    return out


def _detect_ranges(text: str) -> list[str]:
    ranges: list[str] = []
    for m in _LENGTH_RANGE.finditer(text):
        a, b = m.group(1), m.group(2)
        ranges.append(f"长度约束 {a}–{b}（字符）")
    if not ranges:
        for m in _SIMPLE_RANGE.finditer(text):
            a, b = m.group(1), m.group(2)
            if int(b) - int(a) <= 256:
                ranges.append(f"数值区间 {a}–{b}")
    for m in _COUNT_TIMES.finditer(text):
        ranges.append(f"次数阈值 {m.group(1)} 次")
    for m in _MINUTES.finditer(text):
        ranges.append(f"时间窗口 {m.group(1)} 分钟")
    # 去重保序
    seen: set[str] = set()
    uniq: list[str] = []
    for r in ranges:
        if r not in seen:
            seen.add(r)
            uniq.append(r)
    return uniq


def _detect_conditions(text: str) -> list[str]:
    conds: list[str] = []
    if re.search(r"失败|错误|无效|不匹配", text):
        conds.append("存在失败/无效输入分支")
    if re.search(r"超过|大于|不少于|达到", text):
        conds.append("存在计数或阈值触发条件")
    if re.search(r"必须|应当|需|要求", text):
        conds.append("强制性约束（必须满足）")
    if re.search(r"如果|当|若", text):
        conds.append("条件语句（若…则…）")
    if re.search(r"无操作|空闲|闲置", text):
        conds.append("空闲/无操作计时条件")
    if re.search(r"格式|校验|合法", text):
        conds.append("格式或校验规则相关条件")
    return conds


def _detect_expected_actions(text: str) -> list[str]:
    acts: list[str] = []
    if re.search(r"锁定|封禁|冻结|禁用账户", text):
        acts.append("账户锁定或访问被拒绝")
    if re.search(r"失效|过期|超时|终止会话", text):
        acts.append("会话失效或退出登录态")
    if re.search(r"拒绝|不允许|禁止登录|401|403", text):
        acts.append("认证失败反馈")
    if re.search(r"成功|通过|授予|允许登录|跳转(?:至)?(?:主页|首页)", text):
        acts.append("认证成功并进入已登录态")
    if re.search(r"跳转|重定向", text):
        acts.append("页面跳转或路由变更")
    if not acts and _detect_inputs(text):
        acts.append("系统根据校验结果给出明确反馈（需结合接口约定）")
    return acts


def _structure_requirements_regex(raw: list[RawRequirement]) -> list[StructuredRequirement]:
    """正则回退：将原始需求列表转为结构化要素。"""
    out: list[StructuredRequirement] = []
    for r in raw:
        t = r.text.strip()
        inputs = _detect_inputs(t)
        ranges = _detect_ranges(t)
        conditions = _detect_conditions(t)
        expected = _detect_expected_actions(t)
        notes_parts = []
        if not inputs:
            notes_parts.append("未识别到明确输入域关键词，已按通用功能需求处理。")
        if ranges:
            notes_parts.append("已从文本抽取量化约束，可用于边界值与等价类。")
        if not conditions:
            notes_parts.append("条件分支较少或隐含，黑盒侧将补充代表性无效类。")
        out.append(
            StructuredRequirement(
                id=r.id,
                text=t,
                inputs=inputs,
                data_ranges=ranges,
                conditions=conditions,
                expected_actions=expected,
                notes=" ".join(notes_parts).strip(),
            )
        )
    return out


def structure_requirements(
    raw: list[RawRequirement],
    llm_config: Optional[LLMConfig] = None,
) -> list[StructuredRequirement]:
    """FR 1.1: 结构化需求。LLM 优先，异常时回退到正则。"""
    if llm_config is not None:
        try:
            from autotest_design.structuring.llm_parser import structure_requirements_llm
            raw_dicts = [{"id": r.id, "text": r.text} for r in raw]
            llm_result = structure_requirements_llm(raw_dicts, llm_config)
            # Convert LLM result back to StructuredRequirement for compatibility
            return _convert_llm_to_structured(llm_result, raw)
        except Exception:
            pass  # fallback to regex
    return _structure_requirements_regex(raw)


def _convert_llm_to_structured(
    llm_result: list,
    raw: list[RawRequirement],
) -> list[StructuredRequirement]:
    """Convert LLM parser output (StructuredReq) to StructuredRequirement for downstream compatibility."""
    out: list[StructuredRequirement] = []
    raw_by_id = {r.id: r for r in raw}
    for item in llm_result:
        original = raw_by_id.get(item.id)
        text = original.text if original else item.original_text
        inputs = [f.name for f in item.input_fields]
        data_ranges = [
            f"长度约束 {f.min}–{f.max}（字符）" if f.field and f.min and f.max
            else f"数值区间 {f.min}–{f.max}" if f.min and f.max
            else f.field
            for f in item.data_ranges
        ]
        out.append(
            StructuredRequirement(
                id=item.id,
                text=text,
                inputs=inputs,
                data_ranges=data_ranges,
                conditions=item.conditions,
                expected_actions=item.expected_actions,
                notes=item.notes,
            )
        )
    return out


def structure_requirements_stub(raw: list[RawRequirement]) -> list[StructuredRequirement]:
    """兼容旧入口。"""
    return structure_requirements(raw)
