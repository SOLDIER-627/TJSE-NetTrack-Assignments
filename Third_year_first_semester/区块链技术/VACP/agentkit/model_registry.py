"""
模型注册系统 (Model Registry)

提供以下功能：
1. 模型注册机制 - 允许用户注册不同的AI模型
2. 模型版本管理 - 支持模型版本控制
3. 任务类型支持 - 文本分类、图像分类等
4. 模型哈希验证 - 确保模型可复现性
5. 模型选择机制 - 允许用户选择使用哪个模型
"""

import hashlib
import json
import time
from typing import Any, Dict, List, Optional
from pathlib import Path
from enum import Enum


class TaskType(Enum):
    """支持的任务类型"""
    TEXT_CLASSIFICATION = "text-classification"      # 文本分类
    CONTENT_MODERATION = "content-moderation"        # 内容审核
    SENTIMENT_ANALYSIS = "sentiment-analysis"        # 情感分析
    IMAGE_CLASSIFICATION = "image-classification"    # 图像分类
    SPEECH_RECOGNITION = "speech-recognition"        # 语音识别


class ModelProvider(Enum):
    """支持的AI模型提供者"""
    OPENAI = "openai"    # OpenAI (GPT-4o, GPT-4, GPT-3.5)
    LOCAL = "local"      # 本地 HuggingFace 模型


class ModelStatus(Enum):
    """模型注册状态"""
    ACTIVE = "active"           # 活跃
    INACTIVE = "inactive"       # 停用
    DEPRECATED = "deprecated"   # 已废弃


class ModelInfo:
    """模型信息容器"""
    
    def __init__(
        self,
        model_id: str,
        name: str,
        provider: ModelProvider,
        model_path: str,  # OpenAI: "gpt-4o", 本地: HuggingFace路径
        task_types: List[TaskType],
        version: str = "1.0.0",
        description: str = "",
        owner: str = "",
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化模型信息
        
        参数:
            model_id: 模型唯一标识符
            name: 模型名称（人类可读）
            provider: AI提供者（openai/local）
            model_path: 模型路径或名称
            task_types: 支持的任务类型列表
            version: 模型版本
            description: 模型描述
            owner: 模型所有者地址（用于区块链）
            config: 额外配置（如temperature等）
        """
        self.model_id = model_id
        self.name = name
        self.provider = provider
        self.model_path = model_path
        self.task_types = task_types
        self.version = version
        self.description = description
        self.owner = owner
        self.config = config or {}
        self.status = ModelStatus.ACTIVE
        self.created_at = int(time.time())
        self.updated_at = int(time.time())
        
        # 计算模型哈希（用于验证）
        self.model_hash = self._compute_hash()
    
    def _compute_hash(self) -> str:
        """计算模型配置的唯一哈希值"""
        hash_data = {
            "model_id": self.model_id,
            "name": self.name,
            "provider": self.provider.value,
            "model_path": self.model_path,
            "version": self.version,
            "config": self.config
        }
        hash_string = json.dumps(hash_data, sort_keys=True)
        return hashlib.sha256(hash_string.encode()).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于序列化）"""
        return {
            "model_id": self.model_id,
            "name": self.name,
            "provider": self.provider.value,
            "model_path": self.model_path,
            "task_types": [t.value for t in self.task_types],
            "version": self.version,
            "description": self.description,
            "owner": self.owner,
            "config": self.config,
            "status": self.status.value,
            "model_hash": self.model_hash,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ModelInfo":
        """从字典创建模型信息"""
        model = cls(
            model_id=data["model_id"],
            name=data["name"],
            provider=ModelProvider(data["provider"]),
            model_path=data["model_path"],
            task_types=[TaskType(t) for t in data["task_types"]],
            version=data.get("version", "1.0.0"),
            description=data.get("description", ""),
            owner=data.get("owner", ""),
            config=data.get("config", {})
        )
        model.status = ModelStatus(data.get("status", "active"))
        model.created_at = data.get("created_at", int(time.time()))
        model.updated_at = data.get("updated_at", int(time.time()))
        model.model_hash = data.get("model_hash", model._compute_hash())
        return model


class ModelRegistry:
    """
    模型注册中心
    
    管理AI模型的注册、版本控制和选择
    
    功能:
    - 注册新模型（OpenAI API、本地HuggingFace）
    - 版本管理
    - 按任务类型筛选
    - 模型哈希验证
    - 持久化到JSON文件
    """
    
    # 默认模型（始终可用）
    DEFAULT_MODELS = [
        {
            "model_id": "gpt-4o",
            "name": "GPT-4o (OpenAI)",
            "provider": "openai",
            "model_path": "gpt-4o",
            "task_types": ["content-moderation", "text-classification", "sentiment-analysis"],
            "version": "1.0.0",
            "description": "OpenAI GPT-4o - 最强大的内容审核模型",
            "config": {"temperature": 0.1, "max_tokens": 500}
        },
        {
            "model_id": "gpt-4o-mini",
            "name": "GPT-4o Mini (OpenAI)",
            "provider": "openai",
            "model_path": "gpt-4o-mini",
            "task_types": ["content-moderation", "text-classification", "sentiment-analysis"],
            "version": "1.0.0",
            "description": "OpenAI GPT-4o Mini - 更快更便宜",
            "config": {"temperature": 0.1, "max_tokens": 500}
        },
        {
            "model_id": "gpt-3.5-turbo",
            "name": "GPT-3.5 Turbo (OpenAI)",
            "provider": "openai",
            "model_path": "gpt-3.5-turbo",
            "task_types": ["content-moderation", "text-classification", "sentiment-analysis"],
            "version": "1.0.0",
            "description": "OpenAI GPT-3.5 - 快速且经济实惠",
            "config": {"temperature": 0.1, "max_tokens": 500}
        }
    ]
    
    def __init__(self, data_dir: Optional[Path] = None):
        """
        初始化模型注册中心
        
        参数:
            data_dir: 存储注册数据的目录（JSON文件）
        """
        self.data_dir = data_dir or Path(__file__).parent.parent / "backend" / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.registry_file = self.data_dir / "model_registry.json"
        
        # 内存中的注册表
        self._models: Dict[str, ModelInfo] = {}
        
        # 加载现有注册表或初始化默认值
        self._load_registry()
    
    def _load_registry(self):
        """从文件加载注册表，如果不存在则初始化默认值"""
        if self.registry_file.exists():
            try:
                with open(self.registry_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for model_data in data.get("models", []):
                        model = ModelInfo.from_dict(model_data)
                        self._models[model.model_id] = model
                print(f"[ModelRegistry] 已加载 {len(self._models)} 个模型")
            except Exception as e:
                print(f"[ModelRegistry] 加载失败: {e}，使用默认配置初始化")
                self._initialize_defaults()
        else:
            self._initialize_defaults()
    
    def _initialize_defaults(self):
        """使用默认模型初始化"""
        for model_data in self.DEFAULT_MODELS:
            model = ModelInfo.from_dict(model_data)
            self._models[model.model_id] = model
        self._save_registry()
        print(f"[ModelRegistry] 已初始化 {len(self._models)} 个默认模型")
    
    def _save_registry(self):
        """保存注册表到文件"""
        try:
            data = {
                "models": [m.to_dict() for m in self._models.values()],
                "updated_at": int(time.time())
            }
            with open(self.registry_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[ModelRegistry] 保存失败: {e}")
    
    def register_model(
        self,
        model_id: str,
        name: str,
        provider: str,
        model_path: str,
        task_types: List[str],
        version: str = "1.0.0",
        description: str = "",
        owner: str = "",
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        注册新的AI模型
        
        参数:
            model_id: 模型唯一标识符
            name: 模型名称（人类可读）
            provider: AI提供者（openai/local）
            model_path: 模型路径（如 "gpt-4o" 或 "distilbert-base-uncased"）
            task_types: 支持的任务类型列表
            version: 模型版本
            description: 模型描述
            owner: 所有者地址（用于区块链）
            config: 额外配置
            
        返回:
            包含注册结果的字典
        """
        # 检查model_id是否已存在
        if model_id in self._models:
            return {
                "success": False,
                "error": f"模型ID '{model_id}' 已存在，请使用 update_model() 更新"
            }
        
        try:
            # 验证provider
            provider_enum = ModelProvider(provider)
            
            # 验证task_types
            task_type_enums = [TaskType(t) for t in task_types]
            
            # 创建模型信息
            model = ModelInfo(
                model_id=model_id,
                name=name,
                provider=provider_enum,
                model_path=model_path,
                task_types=task_type_enums,
                version=version,
                description=description,
                owner=owner,
                config=config
            )
            
            # 注册
            self._models[model_id] = model
            self._save_registry()
            
            return {
                "success": True,
                "model": model.to_dict(),
                "message": f"模型 '{name}' 注册成功"
            }
            
        except ValueError as e:
            return {
                "success": False,
                "error": f"无效参数: {str(e)}"
            }
    
    def get_model(self, model_id: str) -> Optional[ModelInfo]:
        """根据ID获取模型"""
        return self._models.get(model_id)
    
    def get_model_dict(self, model_id: str) -> Optional[Dict[str, Any]]:
        """获取模型信息（字典格式）"""
        model = self.get_model(model_id)
        return model.to_dict() if model else None
    
    def list_models(
        self,
        task_type: Optional[str] = None,
        provider: Optional[str] = None,
        status: str = "active"
    ) -> List[Dict[str, Any]]:
        """
        列出所有注册的模型（支持筛选）
        
        参数:
            task_type: 按任务类型筛选
            provider: 按提供者筛选
            status: 按状态筛选（默认: active）
            
        返回:
            模型信息字典列表
        """
        result = []
        
        for model in self._models.values():
            # 按状态筛选
            if status and model.status.value != status:
                continue
            
            # 按提供者筛选
            if provider and model.provider.value != provider:
                continue
            
            # 按任务类型筛选
            if task_type:
                task_type_values = [t.value for t in model.task_types]
                if task_type not in task_type_values:
                    continue
            
            result.append(model.to_dict())
        
        return result
    
    def update_model(
        self,
        model_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        更新模型信息
        
        参数:
            model_id: 要更新的模型ID
            updates: 要更新的字段字典
            
        返回:
            更新结果
        """
        if model_id not in self._models:
            return {
                "success": False,
                "error": f"模型ID '{model_id}' 不存在"
            }
        
        model = self._models[model_id]
        
        # 更新允许修改的字段
        if "name" in updates:
            model.name = updates["name"]
        if "description" in updates:
            model.description = updates["description"]
        if "config" in updates:
            model.config.update(updates["config"])
        if "status" in updates:
            model.status = ModelStatus(updates["status"])
        if "version" in updates:
            model.version = updates["version"]
        
        model.updated_at = int(time.time())
        model.model_hash = model._compute_hash()
        
        self._save_registry()
        
        return {
            "success": True,
            "model": model.to_dict(),
            "message": f"模型 '{model_id}' 更新成功"
        }
    
    def delete_model(self, model_id: str) -> Dict[str, Any]:
        """
        删除模型（软删除 - 标记为停用）
        
        参数:
            model_id: 要删除的模型ID
            
        返回:
            删除结果
        """
        if model_id not in self._models:
            return {
                "success": False,
                "error": f"模型ID '{model_id}' 不存在"
            }
        
        # 禁止删除默认模型
        default_ids = [m["model_id"] for m in self.DEFAULT_MODELS]
        if model_id in default_ids:
            return {
                "success": False,
                "error": f"无法删除默认模型 '{model_id}'"
            }
        
        # 软删除
        self._models[model_id].status = ModelStatus.INACTIVE
        self._models[model_id].updated_at = int(time.time())
        self._save_registry()
        
        return {
            "success": True,
            "message": f"模型 '{model_id}' 已标记为停用"
        }
    
    def verify_model_hash(self, model_id: str, expected_hash: str) -> bool:
        """
        验证模型哈希（确保可复现性）
        
        参数:
            model_id: 要验证的模型ID
            expected_hash: 期望的哈希值
            
        返回:
            哈希是否匹配
        """
        model = self.get_model(model_id)
        if not model:
            return False
        return model.model_hash == expected_hash
    
    def get_default_model(self, task_type: str = "content-moderation") -> Optional[str]:
        """
        获取指定任务类型的默认模型ID
        
        参数:
            task_type: 任务类型
            
        返回:
            默认模型ID，如果没有则返回None
        """
        # 内容审核优先使用GPT-4o-mini（性价比高）
        if task_type == "content-moderation":
            if "gpt-4o-mini" in self._models:
                return "gpt-4o-mini"
            if "gpt-4o" in self._models:
                return "gpt-4o"
        
        # 查找第一个支持该任务类型的活跃模型
        for model in self._models.values():
            if model.status == ModelStatus.ACTIVE:
                task_type_values = [t.value for t in model.task_types]
                if task_type in task_type_values:
                    return model.model_id
        
        return None


# 单例实例
_registry_instance: Optional[ModelRegistry] = None


def get_model_registry(data_dir: Optional[Path] = None) -> ModelRegistry:
    """获取ModelRegistry单例实例"""
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = ModelRegistry(data_dir)
    return _registry_instance
