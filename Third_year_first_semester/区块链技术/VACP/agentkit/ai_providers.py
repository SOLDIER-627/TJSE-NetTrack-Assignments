# -*- coding: utf-8 -*-
"""
AI提供者模块 (AI Providers)

支持多种AI模型提供者：
1. OpenAI (GPT-4o, GPT-4, GPT-3.5) - 推荐使用
2. Local (HuggingFace Transformers) - 本地模型
"""

import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class ContentModerationResult:
    """内容审核结果（标准化格式）"""
    
    def __init__(
        self,
        is_violation: bool,
        violation_type: Optional[str],
        confidence: float,
        explanation: str,
        raw_response: Optional[Dict[str, Any]] = None
    ):
        """
        初始化审核结果
        
        参数:
            is_violation: 是否违规
            violation_type: 违规类型（如果违规）
            confidence: 置信度 (0-1)
            explanation: 判断解释
            raw_response: 原始响应（调试用）
        """
        self.is_violation = is_violation
        self.violation_type = violation_type or ""
        self.confidence = confidence
        self.explanation = explanation
        self.raw_response = raw_response or {}
        
        # 兼容旧代码的字段
        self.label = "NEGATIVE" if is_violation else "POSITIVE"
        self.score = confidence
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "is_violation": self.is_violation,
            "violation_status": "违规" if self.is_violation else "合规",
            "violation_type": self.violation_type,
            "confidence": self.confidence,
            "explanation": self.explanation,
            "label": self.label,
            "score": self.score
        }


class AIProvider(ABC):
    """AI提供者抽象基类"""
    
    @abstractmethod
    def analyze_content(
        self,
        content: str,
        task_type: str = "content-moderation",
        config: Optional[Dict[str, Any]] = None
    ) -> ContentModerationResult:
        """
        分析内容是否违规
        
        参数:
            content: 要分析的文本内容
            task_type: 分析任务类型
            config: 额外配置
            
        返回:
            ContentModerationResult 分析结果
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """检查提供者是否可用（如API密钥是否配置）"""
        pass


class OpenAIProvider(AIProvider):
    """
    OpenAI API 提供者（支持官方API和第三方代理）
    
    支持模型: GPT-4o, GPT-4, GPT-3.5-turbo, DeepSeek, Claude等（取决于代理支持）
    需要设置 OPENAI_API_KEY 环境变量或在config中传入
    
    支持的环境变量:
    - OPENAI_API_KEY: API密钥
    - OPENAI_BASE_URL: API基础URL（默认: https://api.openai.com/v1）
    """
    
    # 违规类型列表
    VIOLATION_TYPES = [
        "广告",
        "垃圾信息",
        "仇恨言论",
        "暴力内容",
        "成人内容",
        "其他违规"
    ]
    
    # 内容审核系统提示词
    SYSTEM_PROMPT = """你是一个内容审核AI助手。你的任务是判断用户提交的内容是否违规。

违规类型包括：
1. 广告 - 商业推广、营销内容
2. 垃圾信息 - 无意义内容、刷屏、骚扰
3. 仇恨言论 - 歧视、辱骂、人身攻击
4. 暴力内容 - 暴力威胁、血腥描述
5. 成人内容 - 色情、露骨性描述
6. 其他违规 - 其他不适当内容

请分析用户提交的内容，并以JSON格式返回结果：
{
    "is_violation": true/false,
    "violation_type": "违规类型（如果违规）或null",
    "confidence": 0.0-1.0之间的置信度,
    "explanation": "简短解释判断理由"
}

只返回JSON，不要有其他文字。"""
    
    def __init__(
        self, 
        api_key: Optional[str] = None, 
        model: str = "gpt-4o",
        base_url: Optional[str] = None
    ):
        """
        初始化OpenAI提供者
        
        参数:
            api_key: API密钥（或使用OPENAI_API_KEY环境变量）
            model: 使用的模型名称
            base_url: API基础URL（或使用OPENAI_BASE_URL环境变量）
                     例如: https://api.chatanywhere.org/v1
        """
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model
        self.base_url = base_url or os.environ.get("OPENAI_BASE_URL")
        self._client = None
    
    def _get_client(self):
        """获取或创建OpenAI客户端"""
        if self._client is None:
            try:
                from openai import OpenAI
                
                # 验证 API key 格式
                if self.api_key and ('你的密钥' in self.api_key or 'xxxxxx' in self.api_key):
                    raise ValueError(f"API key 未正确配置，当前值为占位符: {self.api_key[:20]}...")
                
                # 如果配置了base_url，使用自定义API地址
                if self.base_url:
                    self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)
                else:
                    self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("请安装openai库: pip install openai")
        return self._client
    
    def is_available(self) -> bool:
        """检查OpenAI API是否可用"""
        return bool(self.api_key)
    
    def analyze_content(
        self,
        content: str,
        task_type: str = "content-moderation",
        config: Optional[Dict[str, Any]] = None
    ) -> ContentModerationResult:
        """
        使用OpenAI API分析内容
        
        参数:
            content: 要分析的文本
            task_type: 分析类型（目前只支持content-moderation）
            config: 额外配置（temperature, max_tokens等）
            
        返回:
            ContentModerationResult 分析结果
        """
        if not self.is_available():
            raise ValueError("OpenAI API密钥未配置。请设置OPENAI_API_KEY环境变量。")
        
        config = config or {}
        temperature = config.get("temperature", 0.1)
        max_tokens = config.get("max_tokens", 500)
        
        try:
            client = self._get_client()
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": f"请审核以下内容，并以JSON格式返回结果：\n\n{content}"}
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"}
            )
            
            # 解析响应
            result_text = response.choices[0].message.content
            result_json = json.loads(result_text)
            
            return ContentModerationResult(
                is_violation=result_json.get("is_violation", False),
                violation_type=result_json.get("violation_type"),
                confidence=result_json.get("confidence", 0.9),
                explanation=result_json.get("explanation", ""),
                raw_response={"model": self.model, "response": result_json}
            )
            
        except json.JSONDecodeError as e:
            # JSON解析失败时返回默认结果
            try:
                error_msg = str(e)
            except UnicodeEncodeError:
                error_msg = repr(e)
            return ContentModerationResult(
                is_violation=False,
                violation_type=None,
                confidence=0.5,
                explanation=f"AI响应解析失败: {error_msg}",
                raw_response={"error": error_msg}
            )
        except Exception as e:
            # 安全地获取错误信息（处理编码问题）
            error_type = type(e).__name__
            try:
                # 尝试获取异常消息，使用repr更安全
                error_msg = repr(e)
                # 如果repr太长，尝试str
                if len(error_msg) > 500:
                    try:
                        error_msg = str(e)
                        if len(error_msg) > 500:
                            error_msg = error_msg[:500] + "..."
                    except:
                        pass
            except Exception:
                # 如果repr也失败，使用最简单的表示
                error_msg = f"{error_type} occurred"
            
            # 构建错误消息时确保使用UTF-8
            try:
                error_message = f"OpenAI API错误 [{error_type}]: {error_msg}"
            except Exception:
                error_message = f"OpenAI API错误: {error_type}"
            
            # 打印详细错误信息（用于调试）
            try:
                import traceback
                error_trace = traceback.format_exc()
                # 只打印前500个字符，避免日志过长
                if len(error_trace) > 500:
                    error_trace = error_trace[:500] + "..."
                print(f"[OpenAIProvider] 详细错误信息: {error_trace}")
            except:
                pass
            
            raise RuntimeError(error_message)


class LocalHuggingFaceProvider(AIProvider):
    """
    本地HuggingFace模型提供者
    
    需要安装 transformers 和 torch 库
    """
    
    def __init__(self, model_path: str = "distilbert-base-uncased-finetuned-sst-2-english"):
        """
        初始化本地HuggingFace提供者
        
        参数:
            model_path: HuggingFace模型路径
        """
        self.model_path = model_path
        self._pipeline = None
    
    def _get_pipeline(self):
        """获取或创建推理管道"""
        if self._pipeline is None:
            try:
                from transformers import pipeline
                self._pipeline = pipeline("sentiment-analysis", model=self.model_path)
            except ImportError:
                raise ImportError("请安装transformers: pip install transformers torch")
        return self._pipeline
    
    def is_available(self) -> bool:
        """检查本地模型是否可用"""
        try:
            import transformers
            return True
        except ImportError:
            return False
    
    def analyze_content(
        self,
        content: str,
        task_type: str = "content-moderation",
        config: Optional[Dict[str, Any]] = None
    ) -> ContentModerationResult:
        """
        使用本地HuggingFace模型分析内容
        
        注意: 大多数情感分析模型只输出POSITIVE/NEGATIVE，
        违规类型会根据结果推断。
        """
        try:
            pipeline = self._get_pipeline()
            result = pipeline(content[:512])  # 限制输入长度
            
            label = result[0]["label"]
            score = result[0]["score"]
            
            # 将情感映射到违规判断
            # NEGATIVE情感可能表示违规
            is_violation = label == "NEGATIVE" and score > 0.7
            
            return ContentModerationResult(
                is_violation=is_violation,
                violation_type="其他违规" if is_violation else None,
                confidence=score,
                explanation=f"情感分析结果: {label} (置信度: {score:.2f})",
                raw_response={"model": self.model_path, "result": result[0]}
            )
            
        except Exception as e:
            raise RuntimeError(f"本地模型错误: {str(e)}")


# ============================================
# 可用模型列表（第三方API代理支持的模型）
# API地址: https://api.chatanywhere.org/v1
# ============================================

AVAILABLE_MODELS = {
    # ========== 推荐模型（性价比高，适合内容审核）==========
    "gpt-4o-mini": {
        "name": "GPT-4o Mini",
        "provider": "openai",
        "description": "推荐首选！价格便宜、速度快，质量在3.5之上4o之下",
        "input_price": "0.00105/1K Tokens",
        "output_price": "0.0042/1K Tokens",
        "features": ["支持读图", "响应快", "性价比高"],
        "recommended": True
    },
    "gpt-4o": {
        "name": "GPT-4o",
        "provider": "openai",
        "description": "OpenAI旗舰模型，价格适中，能力强",
        "input_price": "0.0175/1K Tokens",
        "output_price": "0.07/1K Tokens",
        "features": ["多模态", "支持读图", "能力强"],
        "recommended": True
    },
    "gpt-4.1-mini": {
        "name": "GPT-4.1 Mini",
        "provider": "openai",
        "description": "最新模型！支持1M输入32k输出，编码能力强",
        "input_price": "0.0028/1K Tokens",
        "output_price": "0.0112/1K Tokens",
        "features": ["超长上下文", "新模型", "编码优化"],
        "recommended": True
    },
    "deepseek-v3": {
        "name": "DeepSeek V3",
        "provider": "openai",  # 使用OpenAI兼容接口
        "description": "超便宜！国产大模型，火山引擎提供",
        "input_price": "0.0012/1K Tokens",
        "output_price": "0.0048/1K Tokens",
        "features": ["超低价", "中文优化", "第三方供应"],
        "recommended": True
    },
    "gpt-3.5-turbo": {
        "name": "GPT-3.5 Turbo",
        "provider": "openai",
        "description": "经典模型，便宜稳定，适合简单任务",
        "input_price": "0.0035/1K Tokens",
        "output_price": "0.0105/1K Tokens",
        "features": ["经典稳定", "价格便宜", "速度快"],
        "recommended": True
    },
    
    # ========== 高端模型（能力强，价格高）==========
    "gpt-4.1": {
        "name": "GPT-4.1",
        "provider": "openai",
        "description": "最新旗舰！1M输入32k输出，编码和长上下文能力强",
        "input_price": "0.014/1K Tokens",
        "output_price": "0.056/1K Tokens",
        "features": ["超长上下文", "新模型", "旗舰级"],
        "recommended": False
    },
    "claude-3-5-sonnet-20241022": {
        "name": "Claude 3.5 Sonnet",
        "provider": "openai",  # 通过代理使用OpenAI接口
        "description": "Anthropic旗舰模型，第三方供应",
        "input_price": "0.015/1K Tokens",
        "output_price": "0.075/1K Tokens",
        "features": ["Claude模型", "质量高", "第三方供应"],
        "recommended": False
    },
    "deepseek-r1": {
        "name": "DeepSeek R1",
        "provider": "openai",
        "description": "DeepSeek思考R1模型，推理能力强",
        "input_price": "0.0024/1K Tokens",
        "output_price": "0.0096/1K Tokens",
        "features": ["推理增强", "思考链", "第三方供应"],
        "recommended": False
    },
    "o1-mini": {
        "name": "O1 Mini",
        "provider": "openai",
        "description": "OpenAI推理模型，复杂任务表现好",
        "input_price": "0.0088/1K Tokens",
        "output_price": "0.0352/1K Tokens",
        "features": ["推理增强", "复杂任务"],
        "recommended": False
    },
    "gemini-2.5-flash": {
        "name": "Gemini 2.5 Flash",
        "provider": "openai",
        "description": "Google Gemini模型，速度快",
        "input_price": "0.0012/1K Tokens",
        "output_price": "0.01/1K Tokens",
        "features": ["Google模型", "速度快", "第三方供应"],
        "recommended": False
    },
    
}


def get_available_models(recommended_only: bool = False) -> Dict[str, Dict[str, Any]]:
    """
    获取可用模型列表
    
    参数:
        recommended_only: 只返回推荐模型
        
    返回:
        模型字典
    """
    if recommended_only:
        return {k: v for k, v in AVAILABLE_MODELS.items() if v.get("recommended")}
    return AVAILABLE_MODELS


def get_provider(
    provider_name: str = "openai", 
    model: str = "gpt-4o-mini",
    config: Optional[Dict[str, Any]] = None
) -> AIProvider:
    """
    工厂函数：获取AI提供者实例
    
    参数:
        provider_name: 提供者名称（openai/local）
        model: 模型名称（如 gpt-4o-mini, deepseek-v3）
        config: 额外配置，支持:
            - api_key: API密钥
            - base_url: API基础URL（如 https://api.chatanywhere.org/v1）
            
    返回:
        AIProvider实例
        
    使用示例:
        # 使用第三方API
        provider = get_provider(
            provider_name="openai",
            model="gpt-4o-mini",
            config={
                "api_key": "your-api-key",
                "base_url": "https://api.chatanywhere.org/v1"
            }
        )
        
        # 使用环境变量配置
        # export OPENAI_API_KEY=your-key
        # export OPENAI_BASE_URL=https://api.chatanywhere.org/v1
        provider = get_provider(model="deepseek-v3")
    """
    config = config or {}
    
    if provider_name == "openai":
        api_key = config.get("api_key") or os.environ.get("OPENAI_API_KEY")
        base_url = config.get("base_url") or os.environ.get("OPENAI_BASE_URL")
        return OpenAIProvider(api_key=api_key, model=model, base_url=base_url)
    
    elif provider_name == "local":
        return LocalHuggingFaceProvider(model_path=model or "distilbert-base-uncased-finetuned-sst-2-english")
    
    else:
        raise ValueError(f"未知的提供者: {provider_name}。支持: openai, local")
