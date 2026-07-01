"""
AgentKit: VACP (可验证AI计算协议) 开发工具包

模块说明:
- AgentRunner: 执行AI内容审核任务
- ModelRegistry: 管理AI模型注册和版本控制
- AIProviders: 支持 OpenAI、本地HuggingFace 提供者
- VACPClient: 区块链交互客户端
- ChallengeHandler: 挑战和投票处理
"""

__version__ = "0.2.0"

from .client import VACPClient
from .agent_runner import AgentRunner, create_runner, create_malicious_runner
from .challenge_handler import ChallengeHandler
from .model_registry import (
    ModelRegistry,
    ModelInfo,
    ModelProvider,
    ModelStatus,
    TaskType,
    get_model_registry
)
from .ai_providers import (
    AIProvider,
    OpenAIProvider,
    LocalHuggingFaceProvider,
    ContentModerationResult,
    get_provider,
    get_available_models,
    AVAILABLE_MODELS
)
from .multi_model_voter import (
    MultiModelVoter,
    VotingStrategy,
    VotingResult,
    ModelVote,
    create_multi_model_voter,
    DEFAULT_MODEL_WEIGHTS
)

__all__ = [
    # 核心模块
    "VACPClient",
    "AgentRunner",
    "create_runner",
    "create_malicious_runner",  # 恶意节点测试
    "ChallengeHandler",
    
    # 模型注册
    "ModelRegistry",
    "ModelInfo",
    "ModelProvider",
    "ModelStatus",
    "TaskType",
    "get_model_registry",
    
    # AI提供者
    "AIProvider",
    "OpenAIProvider",
    "LocalHuggingFaceProvider",
    "ContentModerationResult",
    "get_provider",
    "get_available_models",
    "AVAILABLE_MODELS",
    
    # 多模型投票
    "MultiModelVoter",
    "VotingStrategy",
    "VotingResult",
    "ModelVote",
    "create_multi_model_voter",
    "DEFAULT_MODEL_WEIGHTS"
]
