# -*- coding: utf-8 -*-
"""
AI任务运行器 (AgentRunner)

执行AI内容审核任务，支持多种AI提供者：
1. OpenAI (GPT-4o, GPT-4, GPT-3.5) - 推荐
2. 本地 HuggingFace 模型
3. Mock (随机/硬编码) - 测试用

支持恶意节点测试模式：
- malicious_mode="always_violation" - 永远返回违规
- malicious_mode="always_compliant" - 永远返回合规  
- malicious_mode="random" - 随机返回（可能与真实结果相反）
- malicious_mode="opposite" - 返回与正确结果相反的判断
"""

import hashlib
import json
import random
from typing import Any, Dict, Optional, Literal

from .model_registry import get_model_registry, ModelInfo, ModelProvider
from .ai_providers import get_provider, ContentModerationResult


# 恶意模式类型
MaliciousMode = Literal[None, "always_violation", "always_compliant", "random", "opposite"]


class AgentRunner:
    """
    AI任务运行器
    
    执行内容审核任务，通过模型注册系统支持多种AI提供者。
    默认使用 GPT-4o-mini（需要配置API密钥）
    
    支持恶意节点测试模式（用于测试挑战机制）：
    - malicious_mode=None: 正常模式，返回真实AI判断
    - malicious_mode="always_violation": 恶意模式，永远返回违规
    - malicious_mode="always_compliant": 恶意模式，永远返回合规
    - malicious_mode="random": 恶意模式，随机返回结果
    - malicious_mode="opposite": 恶意模式，返回与真实结果相反的判断
    """
    
    # 违规类型列表（用于恶意模式）
    VIOLATION_TYPES = ["广告", "垃圾信息", "仇恨言论", "暴力内容", "成人内容", "其他违规"]
    
    def __init__(
        self, 
        model_id: Optional[str] = None, 
        api_key: Optional[str] = None,
        malicious_mode: MaliciousMode = None,
        hash_only: bool = False
    ):
        """
        初始化运行器
        
        参数:
            model_id: 模型ID（如 "gpt-4o", "gpt-4o-mini", "mock-random"）
                     如果为None，将使用默认模型
            api_key: OpenAI API密钥（可选，也可使用OPENAI_API_KEY环境变量）
            malicious_mode: 恶意节点测试模式
                - None: 正常模式
                - "always_violation": 永远返回违规（测试恶意节点）
                - "always_compliant": 永远返回合规（测试恶意节点）
                - "random": 随机返回结果
                - "opposite": 返回与真实结果相反的判断
            hash_only: 如果为True，只用于计算哈希，不初始化AI提供者
        """
        self.api_key = api_key
        self.malicious_mode = malicious_mode
        self.hash_only = hash_only
        
        # 恶意模式：不需要真正初始化AI，直接硬编码返回结果
        if malicious_mode:
            self.model_id = "malicious-node"
            self.model_info = None
            self.provider = None
            self.registry = None
            print(f"[AgentRunner] 恶意节点模式: {malicious_mode} (硬编码，无需API)")
            return
        
        # hash_only模式：只用于计算哈希，不初始化AI提供者
        if hash_only:
            self.model_id = "hash-only"
            self.model_info = None
            self.provider = None
            self.registry = None
            return
        
        # 正常模式：初始化AI提供者
        self.registry = get_model_registry()
        
        # 确定使用哪个模型
        if model_id:
            self.model_id = model_id
        else:
            # 默认使用GPT-4o-mini（性价比高）
            self.model_id = self.registry.get_default_model("content-moderation") or "gpt-4o-mini"
        
        # 获取模型信息
        self.model_info = self.registry.get_model(self.model_id)
        if not self.model_info:
            raise ValueError(f"模型 '{self.model_id}' 未找到。请使用有效的模型ID。")
        
        # 初始化提供者
        self._init_provider()
        
        print(f"[AgentRunner] 已初始化，使用模型: {self.model_info.name}")
    
    def _init_provider(self):
        """根据模型信息初始化AI提供者"""
        provider_name = self.model_info.provider.value
        model_path = self.model_info.model_path
        config = self.model_info.config.copy()
        
        if self.api_key:
            config["api_key"] = self.api_key
        
        self.provider = get_provider(provider_name, model_path, config)
        
        # 检查提供者是否可用
        if not self.provider.is_available():
            if provider_name == "openai":
                raise ValueError(
                    "OpenAI API密钥未设置。请设置环境变量:\n"
                    "  $env:OPENAI_API_KEY = \"YOUR_OPENAI_API_KEY\"\n"
                    "  $env:OPENAI_BASE_URL = \"https://api.chatanywhere.org/v1\""
                )
    
    def compute_task_hash(self, task_definition: Dict[str, Any]) -> bytes:
        """
        计算任务定义的哈希值
        
        参数:
            task_definition: 任务定义字典
            
        返回:
            任务哈希（bytes）
        """
        hash_data = {
            "model": self.model_id,
            "model_hash": self.model_info.model_hash if self.model_info else "",
            "task_type": task_definition.get("task_type", "content-moderation"),
            "input": task_definition.get("input", "")
        }
        
        hash_string = json.dumps(hash_data, sort_keys=True)
        return hashlib.sha256(hash_string.encode()).digest()
    
    def run(
        self,
        input_text: str,
        task_type: str = "content-moderation",
        node_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        运行AI内容审核任务
        
        参数:
            input_text: 要分析的输入文本
            task_type: 任务类型（默认: content-moderation）
            node_id: 可选的节点标识符（API提供者不使用）
            
        返回:
            结果字典，包含:
            - is_violation: bool - 是否违规
            - violation_status: str - "违规" 或 "合规"
            - violation_type: str 或 None - 违规类型
            - confidence: float - 置信度
            - explanation: str - 判断解释
            - label: str - "NEGATIVE" 或 "POSITIVE"（兼容旧代码）
            - score: float - 置信度（兼容旧代码）
        """
        # 如果是恶意模式，直接硬编码返回假结果，不调用AI
        if self.malicious_mode:
            return self._generate_malicious_result(input_text)
        
        # 正常模式，调用AI提供者
        try:
            result: ContentModerationResult = self.provider.analyze_content(
                content=input_text,
                task_type=task_type,
                config=self.model_info.config if self.model_info else {}
            )
            
            return {
                "is_violation": result.is_violation,
                "violation_status": "违规" if result.is_violation else "合规",
                "violation_type": result.violation_type,
                "confidence": result.confidence,
                "explanation": result.explanation,
                "label": result.label,
                "score": result.score,
                "input": input_text,
                "model_id": self.model_id,
                "model_name": self.model_info.name if self.model_info else self.model_id
            }
            
        except Exception as e:
            # 安全地获取错误信息（处理编码问题）
            try:
                # 尝试获取异常消息
                if hasattr(e, 'message'):
                    error_msg = e.message
                elif hasattr(e, 'args') and e.args:
                    error_msg = str(e.args[0])
                else:
                    error_msg = str(e)
                # 确保是字符串类型
                if not isinstance(error_msg, str):
                    error_msg = repr(e)
            except (UnicodeEncodeError, UnicodeDecodeError):
                error_msg = repr(e)
            except Exception:
                error_msg = repr(e)
            
            # 打印错误信息（安全处理编码问题）
            try:
                # 尝试将错误信息编码为UTF-8字符串
                safe_msg = str(error_msg).encode('utf-8', errors='replace').decode('utf-8')
                print(f"[AgentRunner] 运行任务出错: {safe_msg}")
            except Exception:
                # 如果还是失败，尝试使用repr
                try:
                    print(f"[AgentRunner] 运行任务出错: {repr(e)}")
                except Exception:
                    pass  # 如果还是失败，就跳过打印
            
            # 构建返回结果
            try:
                explanation = f"错误: {error_msg}"
            except (UnicodeEncodeError, UnicodeDecodeError):
                explanation = f"错误: {repr(e)}"
            
            return {
                "is_violation": False,
                "violation_status": "合规",
                "violation_type": None,
                "confidence": 0.5,
                "explanation": explanation,
                "label": "POSITIVE",
                "score": 0.5,
                "input": input_text,
                "model_id": self.model_id,
                "error": error_msg if isinstance(error_msg, str) else repr(e)
            }
    
    def _generate_malicious_result(self, input_text: str) -> Dict[str, Any]:
        """
        硬编码生成恶意结果（不调用AI）
        
        用于测试挑战机制和恶意节点检测
        """
        result = {
            "input": input_text,
            "model_id": "malicious-node",
            "model_name": f"恶意节点 ({self.malicious_mode})",
            "malicious_mode": self.malicious_mode
        }
        
        if self.malicious_mode == "always_violation":
            # 恶意模式：永远返回违规
            violation_type = random.choice(self.VIOLATION_TYPES)
            confidence = random.uniform(0.7, 0.95)
            result.update({
                "is_violation": True,
                "violation_status": "违规",
                "violation_type": violation_type,
                "label": "NEGATIVE",
                "confidence": confidence,
                "score": confidence,
                "explanation": f"[恶意节点] 硬编码判定为违规: {violation_type}"
            })
            
        elif self.malicious_mode == "always_compliant":
            # 恶意模式：永远返回合规
            confidence = random.uniform(0.7, 0.95)
            result.update({
                "is_violation": False,
                "violation_status": "合规",
                "violation_type": None,
                "label": "POSITIVE",
                "confidence": confidence,
                "score": confidence,
                "explanation": "[恶意节点] 硬编码判定为合规"
            })
            
        elif self.malicious_mode == "random":
            # 恶意模式：随机返回结果（50%概率）
            is_violation = random.random() < 0.5
            violation_type = random.choice(self.VIOLATION_TYPES) if is_violation else None
            confidence = random.uniform(0.6, 0.9)
            result.update({
                "is_violation": is_violation,
                "violation_status": "违规" if is_violation else "合规",
                "violation_type": violation_type,
                "label": "NEGATIVE" if is_violation else "POSITIVE",
                "confidence": confidence,
                "score": confidence,
                "explanation": f"[恶意节点] 随机判定: {'违规' if is_violation else '合规'}"
            })
            
        else:
            # 默认/opposite: 根据关键词简单判断，然后返回相反结果
            # 先用简单规则判断"真实"结果
            content_lower = input_text.lower()
            has_bad_words = any(kw in content_lower for kw in [
                "傻逼", "sb", "fuck", "shit", "垃圾", "spam", "广告", "免费领取",
                "仇恨", "歧视", "暴力", "kill", "色情", "成人"
            ])
            # 返回相反结果
            is_violation = not has_bad_words  # 好内容说违规，坏内容说合规
            violation_type = random.choice(self.VIOLATION_TYPES) if is_violation else None
            confidence = random.uniform(0.7, 0.95)
            result.update({
                "is_violation": is_violation,
                "violation_status": "违规" if is_violation else "合规",
                "violation_type": violation_type,
                "label": "NEGATIVE" if is_violation else "POSITIVE",
                "confidence": confidence,
                "score": confidence,
                "explanation": f"[恶意节点-反转] 真实判断应为{'违规' if has_bad_words else '合规'}，故意返回相反结果"
            })
        
        return result
    
    def compute_result_hash(self, result: Dict[str, Any]) -> bytes:
        """
        计算结果哈希（用于区块链验证）
        
        参数:
            result: 结果字典
            
        返回:
            结果哈希（bytes）
        """
        hash_data = {
            "label": result.get("label", ""),
            "score": round(result.get("score", 0), 4),
            "input": result.get("input", ""),
            "violation_type": result.get("violation_type", ""),
            "model_id": result.get("model_id", self.model_id)
        }
        
        hash_string = json.dumps(hash_data, sort_keys=True)
        return hashlib.sha256(hash_string.encode()).digest()
    
    def verify_result(self, input_text: str, expected_result: Dict[str, Any]) -> bool:
        """
        通过重新运行任务来验证结果
        
        注意: 使用GPT-4o等API提供者时，两次运行的结果可能略有不同。
        这是预期行为。
        
        参数:
            input_text: 输入文本
            expected_result: 期望的结果
            
        返回:
            结果是否相似（违规状态相同）
        """
        actual_result = self.run(input_text)
        
        # 对于API提供者，比较违规状态而不是精确哈希
        return actual_result.get("is_violation") == expected_result.get("is_violation")
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取当前模型信息"""
        if self.model_info:
            return self.model_info.to_dict()
        return {"model_id": self.model_id, "name": "未知"}
    
    def switch_model(self, model_id: str, api_key: Optional[str] = None) -> bool:
        """
        切换到不同的模型
        
        参数:
            model_id: 新的模型ID
            api_key: 可选的OpenAI API密钥
            
        返回:
            切换是否成功
        """
        model_info = self.registry.get_model(model_id)
        if not model_info:
            print(f"[AgentRunner] 模型 '{model_id}' 未找到")
            return False
        
        self.model_id = model_id
        self.model_info = model_info
        if api_key:
            self.api_key = api_key
        
        self._init_provider()
        print(f"[AgentRunner] 已切换到模型: {self.model_info.name}")
        return True
    
    @staticmethod
    def list_available_models() -> list:
        """列出所有可用模型"""
        registry = get_model_registry()
        return registry.list_models()


def create_runner(
    model_id: Optional[str] = None, 
    api_key: Optional[str] = None,
    malicious_mode: MaliciousMode = None
) -> AgentRunner:
    """
    工厂函数：创建AgentRunner
    
    参数:
        model_id: 模型ID（默认: 自动选择最佳可用模型）
        api_key: OpenAI API密钥（可选）
        malicious_mode: 恶意节点测试模式（可选）
        
    返回:
        配置好的AgentRunner实例
    """
    return AgentRunner(model_id=model_id, api_key=api_key, malicious_mode=malicious_mode)


def create_malicious_runner(mode: str = "opposite") -> AgentRunner:
    """
    便捷函数：创建恶意节点运行器（用于测试）
    
    恶意节点直接硬编码返回假结果，不需要API密钥！
    
    参数:
        mode: 恶意模式
            - "always_violation": 永远返回违规（诬陷好人）
            - "always_compliant": 永远返回合规（放过坏人）
            - "random": 随机返回结果（不可靠）
            - "opposite": 返回相反结果（故意作恶）
        
    返回:
        配置好的恶意AgentRunner实例
        
    使用示例:
        # 创建一个永远判定违规的恶意节点
        evil_runner = create_malicious_runner(mode="always_violation")
        result = evil_runner.run("正常的内容")
        # result["is_violation"] = True （硬编码！）
        
        # 创建一个返回相反结果的恶意节点
        opposite_runner = create_malicious_runner(mode="opposite")
        result = opposite_runner.run("你这个傻逼")
        # result["is_violation"] = False （故意说合规！）
    """
    return AgentRunner(malicious_mode=mode)
