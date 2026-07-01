"""
FR 3.0 — 黑盒用例：等价类划分、边界值分析、决策表（ISO 29119-4 常用技术）。

按每条结构化需求生成可追溯到需求 ID 的具体步骤与测试数据（登录域优先，其它需求回退到通用模板）。
"""

from __future__ import annotations

import re
from typing import Optional

from autotest_design.llm.config import LLMConfig
from autotest_design.blackbox.techniques import BlackBoxTechnique
from autotest_design.models.requirements_model import StructuredRequirement
from autotest_design.models.risk_model import RiskRecord
from autotest_design.models.testcase_model import BlackBoxCase

_LEN_BOUNDS = re.compile(r"长度约束\s*(\d+)\s*[–\-~～]\s*(\d+)\s*（字符）")
_FAIL_THRESHOLD = re.compile(r"次数阈值\s*(\d+)\s*次")
_MINUTES_WIN = re.compile(r"时间窗口\s*(\d+)\s*分钟")


def _risk_label(risks: list[RiskRecord], req_id: str) -> str:
    for rr in risks:
        if rr.requirement_id == req_id:
            return f"[优先级 {rr.test_priority.upper()} / 风险 {rr.risk_score}] "
    return ""


def _parse_length_bounds(s: StructuredRequirement) -> tuple[int, int] | None:
    for line in s.data_ranges:
        m = _LEN_BOUNDS.search(line.replace("—", "–"))
        if m:
            return int(m.group(1)), int(m.group(2))
    # 回退：从正文直接匹配
    m2 = re.search(r"(\d+)\s*[–\-~～]\s*(\d+)", s.text)
    if m2 and ("字符" in s.text or "长度" in s.text):
        a, b = int(m2.group(1)), int(m2.group(2))
        if 0 < b - a < 500:
            return a, b
    return None


def _parse_lock_threshold(s: StructuredRequirement) -> tuple[int, int] | None:
    fails: int | None = None
    minutes: int | None = None
    for line in s.data_ranges:
        m1 = _FAIL_THRESHOLD.search(line)
        if m1:
            fails = int(m1.group(1))
        m2 = _MINUTES_WIN.search(line)
        if m2:
            minutes = int(m2.group(1))
    if fails is not None and minutes is not None:
        return fails, minutes
    # 从正文猜测「N 次」「M 分钟」
    mt = re.search(r"(\d+)\s*次", s.text)
    mm = re.search(r"(\d+)\s*分钟", s.text)
    if mt and mm:
        return int(mt.group(1)), int(mm.group(1))
    return None


def _cases_for_length(
    s: StructuredRequirement,
    risks: list[RiskRecord],
    lo: int,
    hi: int,
) -> list[BlackBoxCase]:
    prefix = _risk_label(risks, s.id)

    # Determine which field this constraint applies to based on inputs and text
    field_name = "用户名"  # default
    field_key = "username"
    if "password" in s.inputs and "密码" in s.text:
        field_name = "密码"
        field_key = "password"
    elif "username" in s.inputs and "用户名" in s.text:
        field_name = "用户名"
        field_key = "username"
    elif s.inputs:
        # Use the first input field name
        field_name = s.inputs[0]
        field_key = s.inputs[0]

    valid_mid = min(max(lo, (lo + hi) // 2), hi)
    valid_value = "u" * valid_mid if valid_mid > 0 else "usr"
    if field_key == "password":
        # Generate a valid password with complexity
        valid_value = "P" + "a" * (valid_mid - 4) + "ss1!"

    eq: list[BlackBoxCase] = [
        BlackBoxCase(
            id=f"{s.id}-EQ-L1",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 合法{field_name}长度（{lo}–{hi}）",
            steps=[
                "打开登录页",
                f"在{field_name}输入长度处于 [{lo},{hi}] 的合法字符",
                "输入符合策略的其他字段并提交",
            ],
            test_data={field_key: valid_value, "other": "valid"},
            expected="认证流程继续（成功则进入已登录态；若其他字段错误则返回明确失败提示）",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-EQ-L2",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — {field_name}过短（非法长度类）",
            steps=["打开登录页", f"输入长度 < {lo} 的{field_name}（若允许输入）", "提交"],
            test_data={field_key: "ab" if lo > 2 else "", "other": "x"},
            expected="拒绝登录或前端校验提示长度不符",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-EQ-L3",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — {field_name}过长（非法长度类）",
            steps=["打开登录页", f"构造长度 > {hi} 的{field_name}字符串", "提交"],
            test_data={field_key: "x" * (hi + 5), "other": "x"},
            expected="拒绝登录或长度校验失败提示",
            traces_to_requirement_ids=[s.id],
        ),
    ]

    # Add format validation case only for username
    if field_key == "username":
        eq.append(BlackBoxCase(
            id=f"{s.id}-EQ-L4",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 非法字符集（若需求限定字母数字下划线）",
            steps=["打开登录页", f"{field_name}包含空格或中文等特殊字符", "提交"],
            test_data={field_key: "bad name!", "other": "x"},
            expected="格式校验失败或拒绝认证",
            traces_to_requirement_ids=[s.id],
        ))

    bva: list[BlackBoxCase] = []
    boundaries = sorted({lo - 1, lo, lo + 1 if lo + 1 <= hi else lo, hi - 1 if hi - 1 >= lo else hi, hi, hi + 1})
    bi = 1
    for length in boundaries:
        if length < 1 and length != lo - 1:
            continue
        sample = ("x" * length) if length > 0 else ""
        if field_key == "password" and length > 0:
            # Generate password with complexity for valid lengths
            if lo <= length <= hi:
                sample = "P" + "a" * (length - 4) + "ss1!"
            else:
                sample = "x" * length
        bva.append(
            BlackBoxCase(
                id=f"{s.id}-BVA-{bi:02d}",
                technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
                title=f"{prefix}边界值 — {field_name}长度 = {length}",
                steps=["打开登录页", f"{field_name}长度 {length}", "提交登录"],
                test_data={f"{field_key}_length": length, f"{field_key}_sample": sample or "(空)", "other": "valid"},
                expected=f"{field_name}长度在合法区间[{lo},{hi}]内则进入认证；否则提示非法",
                traces_to_requirement_ids=[s.id],
            )
        )
        bi += 1

    dt = BlackBoxCase(
        id=f"{s.id}-DT-A1",
        technique=BlackBoxTechnique.DECISION_TABLE.value,
        title=f"{prefix}决策表 — {field_name}格式 × 其他字段正确性",
        steps=[
            f"规则：R1 {field_name}格式合法且其他字段正确 → 登录成功",
            f"规则：R2 {field_name}格式合法且其他字段错误 → 提示错误",
            f"规则：R3 {field_name}格式非法 → 拒绝或前端拦截",
            "依次执行下列组合（见 test_data.rows）",
        ],
        test_data={
            "conditions": [f"{field_name}格式合法", "其他字段正确"],
            "rows": [
                {f"{field_name}格式合法": True, "其他字段正确": True, "预期": "登录成功"},
                {f"{field_name}格式合法": True, "其他字段正确": False, "预期": "错误提示"},
                {f"{field_name}格式合法": False, "其他字段正确": True, "预期": "格式/长度错误优先提示"},
                {f"{field_name}格式合法": False, "其他字段正确": False, "预期": "格式/长度错误优先提示"},
            ],
        },
        expected="四种组合结果与预期列一致",
        traces_to_requirement_ids=[s.id],
    )

    return eq + bva + [dt]


def _cases_for_lockout(
    s: StructuredRequirement,
    risks: list[RiskRecord],
    n_fail: int,
    lock_minutes: int,
) -> list[BlackBoxCase]:
    prefix = _risk_label(risks, s.id)
    eq = [
        BlackBoxCase(
            id=f"{s.id}-EQ-F1",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 连续失败次数低于阈值（未触发锁定）",
            steps=[
                "准备测试账号",
                f"连续输入错误密码 {max(0, n_fail - 1)} 次",
                "第 n_fail 次输入正确密码",
            ],
            test_data={"wrong_attempts": n_fail - 1, "correct_password_next": True},
            expected="账户仍可登录，未被锁定",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-EQ-F2",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 达到阈值触发锁定",
            steps=[
                "准备测试账号",
                f"连续错误密码 {n_fail} 次",
                "尝试再次登录（正确密码）",
            ],
            test_data={"wrong_attempts": n_fail},
            expected=f"账户锁定或拒绝登录，提示剩余锁定时间约 {lock_minutes} 分钟策略",
            traces_to_requirement_ids=[s.id],
        ),
    ]

    bva = [
        BlackBoxCase(
            id=f"{s.id}-BVA-F1",
            technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
            title=f"{prefix}边界值 — 失败次数 = {n_fail - 1}（不应锁定）",
            steps=["错误密码若干次", "记录系统响应"],
            test_data={"fail_count": n_fail - 1},
            expected="未进入锁定态",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-BVA-F2",
            technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
            title=f"{prefix}边界值 — 失败次数 = {n_fail}（应锁定）",
            steps=["错误密码若干次", "验证锁定提示"],
            test_data={"fail_count": n_fail},
            expected="锁定或等价防护生效",
            traces_to_requirement_ids=[s.id],
        ),
    ]

    dt = BlackBoxCase(
        id=f"{s.id}-DT-F1",
        technique=BlackBoxTechnique.DECISION_TABLE.value,
        title=f"{prefix}决策表 — 失败次数 × 锁定时长是否届满",
        steps=["针对下列组合执行登录尝试并记录状态迁移"],
        test_data={
            "conditions": [f"连续失败≥{n_fail}", f"锁定后已过 {lock_minutes} 分钟"],
            "rows": [
                {f"连续失败≥{n_fail}": False, f"已过{lock_minutes}分": False, "预期": "正常认证路径"},
                {f"连续失败≥{n_fail}": True, f"已过{lock_minutes}分": False, "预期": "仍处于锁定窗内"},
                {f"连续失败≥{n_fail}": True, f"已过{lock_minutes}分": True, "预期": "锁定解除后可登录"},
            ],
        },
        expected="决策表输出与账户状态一致",
        traces_to_requirement_ids=[s.id],
    )

    return eq + bva + [dt]


def _cases_for_session_timeout(s: StructuredRequirement, risks: list[RiskRecord]) -> list[BlackBoxCase]:
    prefix = _risk_label(risks, s.id)
    minutes = None
    for line in s.data_ranges:
        m = _MINUTES_WIN.search(line)
        if m:
            minutes = int(m.group(1))
            break
    if minutes is None:
        m2 = re.search(r"(\d+)\s*分钟", s.text)
        minutes = int(m2.group(1)) if m2 else 30

    eq = [
        BlackBoxCase(
            id=f"{s.id}-EQ-S1",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 会话仍有效（空闲时间短于阈值）",
            steps=["登录成功", f"在 {minutes} 分钟内无关键操作但保持页面活跃（按实现）", "访问受保护资源"],
            test_data={"idle_simulation_seconds": max(1, minutes * 60 // 4)},
            expected="仍可访问受保护资源（若实现依赖滑动续期则记录实际策略）",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-EQ-S2",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 会话失效（超过空闲阈值）",
            steps=["登录成功", f"模拟空闲 ≥ {minutes} 分钟（或调整服务端时钟/令牌 TTL）", "访问受保护资源"],
            test_data={"idle_target_minutes": minutes},
            expected="重定向登录或 401/403，需重新认证",
            traces_to_requirement_ids=[s.id],
        ),
    ]

    secs = minutes * 60
    bva = [
        BlackBoxCase(
            id=f"{s.id}-BVA-S1",
            technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
            title=f"{prefix}边界值 — 空闲时长 = {minutes} 分钟 − 1 秒",
            steps=["登录后等待至临界点稍低于阈值", "请求受保护接口"],
            test_data={"idle_seconds": secs - 1},
            expected="会话仍有效（若策略为严格 ≥ 则按实现微调）",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-BVA-S2",
            technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
            title=f"{prefix}边界值 — 空闲时长 = {minutes} 分钟 + 1 秒",
            steps=["登录后等待超过阈值", "请求受保护接口"],
            test_data={"idle_seconds": secs + 1},
            expected="会话失效行为触发",
            traces_to_requirement_ids=[s.id],
        ),
    ]

    dt = BlackBoxCase(
        id=f"{s.id}-DT-S1",
        technique=BlackBoxTechnique.DECISION_TABLE.value,
        title=f"{prefix}决策表 — 已登录 × 会话是否超时",
        steps=["验证登录态与会话 TTL 的布尔组合"],
        test_data={
            "conditions": ["用户已登录", "会话超过空闲阈值"],
            "rows": [
                {"用户已登录": True, "会话超过空闲阈值": False, "预期": "资源可访问"},
                {"用户已登录": True, "会话超过空闲阈值": True, "预期": "需重新登录"},
                {"用户已登录": False, "会话超过空闲阈值": False, "预期": "跳转登录"},
                {"用户已登录": False, "会话超过空闲阈值": True, "预期": "跳转登录"},
            ],
        },
        expected="表格四象限结果一致",
        traces_to_requirement_ids=[s.id],
    )

    return eq + bva + [dt]


def _cases_for_email(s: StructuredRequirement, risks: list[RiskRecord]) -> list[BlackBoxCase]:
    prefix = _risk_label(risks, s.id)
    eq = [
        BlackBoxCase(
            id=f"{s.id}-EQ-E1",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 合法邮箱格式",
            steps=["在注册/登录辅助流程输入标准邮箱", "提交"],
            test_data={"email": "user.name+tag@example.com"},
            expected="通过格式校验",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-EQ-E2",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 明显非法邮箱",
            steps=["输入缺少 @ 或域名的字符串", "提交"],
            test_data={"email": "not-an-email"},
            expected="校验失败提示",
            traces_to_requirement_ids=[s.id],
        ),
    ]
    bva = [
        BlackBoxCase(
            id=f"{s.id}-BVA-E1",
            technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
            title=f"{prefix}边界值 — 最短可用邮箱（local@dom）",
            steps=["输入最短但仍合法的邮箱变体", "提交"],
            test_data={"email": "a@b.co"},
            expected="按 RFC 子集策略接受或拒绝（记录实际规则）",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-BVA-E2",
            technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
            title=f"{prefix}边界值 — 超长邮箱本地部分",
            steps=["构造接近长度上限的 local-part", "提交"],
            test_data={"email": ("x" * 64) + "@example.com"},
            expected="超长拒绝或截断策略可见",
            traces_to_requirement_ids=[s.id],
        ),
    ]
    dt = BlackBoxCase(
        id=f"{s.id}-DT-E1",
        technique=BlackBoxTechnique.DECISION_TABLE.value,
        title=f"{prefix}决策表 — 邮箱格式 × 是否已注册",
        steps=["组合执行注册/找回密码流程"],
        test_data={
            "conditions": ["邮箱格式合法", "邮箱已在系统中注册"],
            "rows": [
                {"邮箱格式合法": True, "邮箱已在系统中注册": False, "预期": "允许继续流程 A"},
                {"邮箱格式合法": True, "邮箱已在系统中注册": True, "预期": "提示已注册或引导登录"},
                {"邮箱格式合法": False, "邮箱已在系统中注册": False, "预期": "格式错误"},
                {"邮箱格式合法": False, "邮箱已在系统中注册": True, "预期": "格式错误优先"},
            ],
        },
        expected="决策输出与业务规则一致",
        traces_to_requirement_ids=[s.id],
    )
    return eq + bva + [dt]


def _generic_cases(s: StructuredRequirement, risks: list[RiskRecord]) -> list[BlackBoxCase]:
    prefix = _risk_label(risks, s.id)
    summary = s.text[:120]
    return [
        BlackBoxCase(
            id=f"{s.id}-EQ-G1",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 主流程代表输入",
            steps=["准备典型有效输入", "执行需求描述的主流程", "观察输出"],
            test_data={"note": summary},
            expected="与需求描述一致的主要成功行为",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-EQ-G2",
            technique=BlackBoxTechnique.EQUIVALENCE_PARTITIONING.value,
            title=f"{prefix}等价类 — 代表性异常输入",
            steps=["构造非法或缺失字段", "触发需求中的防护分支"],
            test_data={"note": summary},
            expected="出现可理解的失败反馈，无崩溃",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-BVA-G1",
            technique=BlackBoxTechnique.BOUNDARY_VALUE_ANALYSIS.value,
            title=f"{prefix}边界值 — 最小与最大代表数据（文本长度或计数）",
            steps=["若有字段长度或计数：分别取最小、略高于最小、略低于最大、最大"],
            test_data={"probe": "min/max representative"},
            expected="边界行为稳定，与错误处理策略一致",
            traces_to_requirement_ids=[s.id],
        ),
        BlackBoxCase(
            id=f"{s.id}-DT-G1",
            technique=BlackBoxTechnique.DECISION_TABLE.value,
            title=f"{prefix}决策表 — 条件组合草稿（需结合评审修订）",
            steps=["列出需求中的条件与动作", "两两组合至少覆盖一次"],
            test_data={
                "conditions": s.conditions[:3] if s.conditions else ["条件A", "条件B"],
                "note": "请在交互审查中补全具体布尔列",
            },
            expected="每种组合对应唯一期望动作（待设计者确认）",
            traces_to_requirement_ids=[s.id],
        ),
    ]


def _generate_blackbox_template(
    structured: list[StructuredRequirement],
    risks: list[RiskRecord],
) -> list[BlackBoxCase]:
    """模板生成（原实现），作为 LLM 回退。"""
    cases: list[BlackBoxCase] = []
    for s in structured:
        bounds = _parse_length_bounds(s)
        lock = _parse_lock_threshold(s)
        is_session = "session" in s.inputs or bool(re.search(r"会话|无操作|空闲|失效", s.text))
        is_email = "email" in s.inputs or bool(re.search(r"邮箱|e-?mail", s.text, re.I))

        chunk: list[BlackBoxCase] = []
        if bounds:
            chunk.extend(_cases_for_length(s, risks, bounds[0], bounds[1]))
        if lock:
            chunk.extend(_cases_for_lockout(s, risks, lock[0], lock[1]))
        if is_session:
            chunk.extend(_cases_for_session_timeout(s, risks))
        if is_email:
            chunk.extend(_cases_for_email(s, risks))

        if not chunk:
            chunk = _generic_cases(s, risks)
        else:
            # 去重 id（若多条规则同时命中）
            seen: set[str] = set()
            deduped: list[BlackBoxCase] = []
            for c in chunk:
                if c.id not in seen:
                    seen.add(c.id)
                    deduped.append(c)
            chunk = deduped

        cases.extend(chunk)
    return cases


def generate_blackbox(
    structured: list[StructuredRequirement],
    risks: list[RiskRecord],
    llm_config: Optional[LLMConfig] = None,
) -> list[BlackBoxCase]:
    """FR 3.0: 黑盒用例生成。LLM 优先，异常时回退到模板。"""
    if llm_config is not None:
        try:
            from autotest_design.blackbox.llm_generator import generate_blackbox_llm
            return generate_blackbox_llm(structured, risks, llm_config)
        except Exception as e:
            # 记录 LLM 失败，回退到模板
            from autotest_design.llm.logger import logger, LogCategory, LogLevel
            logger.log(
                category=LogCategory.PIPELINE,
                level=LogLevel.WARNING,
                message=f"LLM 黑盒用例生成失败，回退到模板: {e}",
            )
    return _generate_blackbox_template(structured, risks)


def generate_blackbox_stub(
    structured: list[StructuredRequirement],
    risks: list[RiskRecord],
) -> list[BlackBoxCase]:
    return generate_blackbox(structured, risks)
