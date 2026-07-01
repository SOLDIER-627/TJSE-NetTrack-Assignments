from autotest_design.whitebox.model import (
    TransitionSpec,
    WhiteboxLoginModel,
    WhiteboxSequence,
    build_login_whitebox_model,
    plan_whitebox_stub,
    whitebox_model_to_dict,
)

# 兼容旧占位名称
WhiteboxModelStub = WhiteboxLoginModel

__all__ = [
    "TransitionSpec",
    "WhiteboxLoginModel",
    "WhiteboxSequence",
    "WhiteboxModelStub",
    "build_login_whitebox_model",
    "plan_whitebox_stub",
    "whitebox_model_to_dict",
]
