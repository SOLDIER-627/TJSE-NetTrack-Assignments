"""
FR 4.0 — 白盒建模：登录子系统的状态转换模型与「全状态」覆盖测试序列。

序列用于指导接口/UI 级测试路径编排；可与目标应用 `target_app/login_system` 对照扩展。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class TransitionSpec:
    """状态迁移：事件 + 守卫条件（文本说明）。"""

    source: str
    target: str
    event: str
    guard: str = ""


@dataclass
class WhiteboxSequence:
    """一条可执行的抽象测试序列（事件级）。"""

    name: str
    events: list[str]
    visited_states_in_order: list[str]
    rationale: str = ""


@dataclass
class WhiteboxLoginModel:
    """登录域参考模型（课堂默认）；可按真实实现替换迁移表。"""

    name: str
    states: list[str]
    transitions: list[TransitionSpec]
    coverage_criterion: str = "全状态覆盖（每条序列可为集成测试脚本蓝图）"
    sequences: list[WhiteboxSequence] = field(default_factory=list)


def build_login_whitebox_model() -> WhiteboxLoginModel:
    """
    构造默认「登录与会话」状态机：
    LoggedOut / Authenticating(可选合并) / LoggedIn / Locked / SessionExpired
    为贴近作业描述，将 Authenticating 合并进迁移事件Guard说明。
    """
    states = ["LoggedOut", "LoggedIn", "Locked", "SessionExpired"]

    transitions = [
        TransitionSpec("LoggedOut", "LoggedIn", "submit_valid_credentials", "凭据校验通过"),
        TransitionSpec("LoggedOut", "LoggedOut", "submit_invalid_credentials", "失败计数未达阈值"),
        TransitionSpec("LoggedOut", "Locked", "account_lock_threshold_reached", "连续失败次数 ≥ N"),
        TransitionSpec("LoggedIn", "LoggedOut", "logout", "用户主动注销"),
        TransitionSpec("LoggedIn", "SessionExpired", "idle_timeout", "空闲超过会话 TTL"),
        TransitionSpec("SessionExpired", "LoggedOut", "session_cleared_or_redirect", "清理令牌 / 重定向登录页"),
        TransitionSpec("Locked", "LoggedOut", "lock_window_elapsed", "锁定时长结束后解锁"),
    ]

    sequences = [
        WhiteboxSequence(
            name="S1 — 成功登录与注销（覆盖 LoggedOut ↔ LoggedIn）",
            events=["submit_valid_credentials", "logout"],
            visited_states_in_order=["LoggedOut", "LoggedIn", "LoggedOut"],
            rationale="验证基本认证与注销闭环",
        ),
        WhiteboxSequence(
            name="S2 — 账户锁定与解锁（覆盖 Locked）",
            events=[
                "account_lock_threshold_reached",
                "lock_window_elapsed",
            ],
            visited_states_in_order=["LoggedOut", "Locked", "LoggedOut"],
            rationale="对接失败锁定与时间窗解锁策略",
        ),
        WhiteboxSequence(
            name="S3 — 会话空闲超时（覆盖 SessionExpired）",
            events=[
                "submit_valid_credentials",
                "idle_timeout",
                "session_cleared_or_redirect",
            ],
            visited_states_in_order=["LoggedOut", "LoggedIn", "SessionExpired", "LoggedOut"],
            rationale="验证会话生命周期与重新登录入口",
        ),
        WhiteboxSequence(
            name="S4 — 补充：无效凭据留在未登录态",
            events=["submit_invalid_credentials"],
            visited_states_in_order=["LoggedOut", "LoggedOut"],
            rationale="负面路径不引入非法状态迁移",
        ),
    ]

    return WhiteboxLoginModel(
        name="login_system_reference_fsm",
        states=states,
        transitions=transitions,
        coverage_criterion="全状态覆盖：S1–S3 访问 LoggedIn / Locked / SessionExpired；S4 巩固 LoggedOut 自环",
        sequences=sequences,
    )


def whitebox_model_to_dict(model: WhiteboxLoginModel) -> dict[str, Any]:
    return {
        "name": model.name,
        "states": model.states,
        "transitions": [asdict(t) for t in model.transitions],
        "coverage_criterion": model.coverage_criterion,
        "sequences": [
            {
                "name": s.name,
                "events": s.events,
                "visited_states_in_order": s.visited_states_in_order,
                "rationale": s.rationale,
            }
            for s in model.sequences
        ],
    }


def plan_whitebox_stub(_module_name: str) -> WhiteboxLoginModel:
    """兼容旧占位接口：返回登录参考模型。"""
    _ = _module_name
    return build_login_whitebox_model()
