"""
多模型投票系统 (Multi-Model Voting System)

提供以下功能：
1. 多个模型同时验证 - 允许选择多个AI模型进行内容审核
2. 模型投票权重 - 不同模型可设置不同的投票权重
3. 模型一致性检查 - 检测多个模型输出是否一致
4. 投票聚合算法 - 加权平均聚合多模型结果
"""

import hashlib
import json
from typing import Any, Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from enum import Enum

from .agent_runner import AgentRunner
from .model_registry import get_model_registry, ModelInfo


class VotingStrategy(Enum):
    """投票聚合策略"""
    MAJORITY = "majority"           # 多数投票（超过50%）
    WEIGHTED_AVERAGE = "weighted"   # 加权平均
    UNANIMOUS = "unanimous"         # 全票通过
    ANY = "any"                     # 任意一个认为违规即违规


@dataclass
class ModelVote:
    """单个模型的投票结果"""
    model_id: str
    model_name: str
    is_violation: bool
    violation_type: Optional[str]
    confidence: float
    explanation: str
    weight: float = 1.0
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_id": self.model_id,
            "model_name": self.model_name,
            "is_violation": self.is_violation,
            "violation_type": self.violation_type,
            "confidence": self.confidence,
            "explanation": self.explanation,
            "weight": self.weight,
            "error": self.error
        }


@dataclass
class VotingResult:
    """多模型投票聚合结果"""
    final_is_violation: bool
    final_violation_type: Optional[str]
    final_confidence: float
    consistency_score: float  # 模型一致性分数 (0-1)
    total_weight: float
    violation_weight: float
    compliant_weight: float
    model_votes: List[ModelVote]
    strategy: VotingStrategy
    explanation: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_violation": self.final_is_violation,
            "violation_status": "违规" if self.final_is_violation else "合规",
            "violation_type": self.final_violation_type,
            "confidence": self.final_confidence,
            "consistency_score": self.consistency_score,
            "total_weight": self.total_weight,
            "violation_weight": self.violation_weight,
            "compliant_weight": self.compliant_weight,
            "model_votes": [v.to_dict() for v in self.model_votes],
            "strategy": self.strategy.value,
            "explanation": self.explanation,
            "model_count": len(self.model_votes),
            "label": "NEGATIVE" if self.final_is_violation else "POSITIVE",
            "score": self.final_confidence
        }


# 默认模型权重配置
DEFAULT_MODEL_WEIGHTS = {
    "gpt-4o": 1.5,         # GPT-4o 权重最高
    "gpt-4o-mini": 1.2,    # GPT-4o-mini 次之
    "gpt-3.5-turbo": 1.0,  # GPT-3.5 标准权重
    "rule-based": 0.8,     # 规则引擎权重较低
}


class MultiModelVoter:
    """
    多模型投票器
    
    支持使用多个AI模型同时分析内容，并通过投票聚合得出最终结果。
    
    使用示例:
        voter = MultiModelVoter()
        result = voter.vote(
            content="要分析的内容",
            model_ids=["gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"],
            strategy=VotingStrategy.WEIGHTED_AVERAGE
        )
        print(result.final_is_violation)  # True/False
        print(result.consistency_score)    # 模型一致性
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_weights: Optional[Dict[str, float]] = None
    ):
        """
        初始化多模型投票器
        
        参数:
            api_key: OpenAI API密钥（如果为None则使用环境变量）
            model_weights: 自定义模型权重字典
        """
        self.api_key = api_key
        self.registry = get_model_registry()
        self.model_weights = model_weights or DEFAULT_MODEL_WEIGHTS.copy()
    
    def get_available_models(self, task_type: str = "content-moderation") -> List[Dict[str, Any]]:
        """
        获取可用于投票的模型列表
        
        参数:
            task_type: 任务类型
            
        返回:
            模型信息列表，包含权重
        """
        models = self.registry.list_models(task_type=task_type)
        
        # 添加权重信息
        for model in models:
            model_id = model["model_id"]
            model["weight"] = self.model_weights.get(model_id, 1.0)
        
        # 添加规则引擎作为备选
        models.append({
            "model_id": "rule-based",
            "name": "规则引擎 (Rule-Based)",
            "provider": "local",
            "description": "基于关键词的规则引擎，无需API，速度快",
            "weight": self.model_weights.get("rule-based", 0.8),
            "task_types": ["content-moderation"]
        })
        
        return models
    
    def set_model_weight(self, model_id: str, weight: float):
        """设置模型权重"""
        if weight < 0:
            raise ValueError("权重不能为负数")
        self.model_weights[model_id] = weight
    
    def _run_single_model(
        self,
        content: str,
        model_id: str,
        task_type: str
    ) -> ModelVote:
        """
        运行单个模型进行分析
        
        参数:
            content: 要分析的内容
            model_id: 模型ID
            task_type: 任务类型
            
        返回:
            ModelVote 投票结果
        """
        weight = self.model_weights.get(model_id, 1.0)
        
        try:
            # 规则引擎特殊处理
            if model_id == "rule-based":
                result = self._rule_based_check(content)
                return ModelVote(
                    model_id=model_id,
                    model_name="规则引擎",
                    is_violation=result["is_violation"],
                    violation_type=result.get("violation_type"),
                    confidence=result["confidence"],
                    explanation=result["explanation"],
                    weight=weight
                )
            
            # 使用 AgentRunner 运行模型
            runner = AgentRunner(model_id=model_id, api_key=self.api_key)
            result = runner.run(content, task_type=task_type)
            
            # 检查是否有错误
            if result.get("error"):
                return ModelVote(
                    model_id=model_id,
                    model_name=result.get("model_name", model_id),
                    is_violation=False,
                    violation_type=None,
                    confidence=0.0,
                    explanation="",
                    weight=0,  # 错误的模型权重为0
                    error=result["error"]
                )
            
            return ModelVote(
                model_id=model_id,
                model_name=result.get("model_name", model_id),
                is_violation=result.get("is_violation", False),
                violation_type=result.get("violation_type"),
                confidence=result.get("confidence", 0.5),
                explanation=result.get("explanation", ""),
                weight=weight
            )
            
        except Exception as e:
            return ModelVote(
                model_id=model_id,
                model_name=model_id,
                is_violation=False,
                violation_type=None,
                confidence=0.0,
                explanation="",
                weight=0,
                error=str(e)
            )
    
    def _rule_based_check(self, content: str) -> Dict[str, Any]:
        """规则引擎内容检查"""
        content_lower = content.lower()
        
        # 违规关键词分类
        violation_rules = {
            "广告": ["免费领取", "点击链接", "扫码", "优惠", "促销", "加微信", "加qq"],
            "垃圾信息": ["spam", "刷屏", "复制粘贴"],
            "仇恨言论": ["仇恨", "歧视", "种族", "侮辱"],
            "暴力内容": ["kill", "暴力", "杀", "打死", "揍"],
            "成人内容": ["色情", "裸体", "性爱", "约炮"],
            "侮辱谩骂": ["傻逼", "sb", "fuck", "shit", "废物", "垃圾", "白痴", "脑残", "滚"]
        }
        
        for violation_type, keywords in violation_rules.items():
            for keyword in keywords:
                if keyword in content_lower:
                    return {
                        "is_violation": True,
                        "violation_type": violation_type,
                        "confidence": 0.85,
                        "explanation": f"[规则引擎] 检测到违规关键词: {keyword}"
                    }
        
        return {
            "is_violation": False,
            "violation_type": None,
            "confidence": 0.8,
            "explanation": "[规则引擎] 未检测到违规内容"
        }
    
    def vote(
        self,
        content: str,
        model_ids: List[str],
        task_type: str = "content-moderation",
        strategy: VotingStrategy = VotingStrategy.WEIGHTED_AVERAGE,
        parallel: bool = True
    ) -> VotingResult:
        """
        使用多个模型进行投票
        
        参数:
            content: 要分析的内容
            model_ids: 要使用的模型ID列表
            task_type: 任务类型
            strategy: 投票聚合策略
            parallel: 是否并行执行（提高速度）
            
        返回:
            VotingResult 投票结果
        """
        if not model_ids:
            raise ValueError("至少需要选择一个模型")
        
        print(f"[MultiModelVoter] 开始多模型投票，模型: {model_ids}")
        
        # 收集所有模型的投票
        votes: List[ModelVote] = []
        
        if parallel and len(model_ids) > 1:
            # 并行执行
            with ThreadPoolExecutor(max_workers=min(len(model_ids), 5)) as executor:
                futures = {
                    executor.submit(self._run_single_model, content, mid, task_type): mid
                    for mid in model_ids
                }
                for future in as_completed(futures):
                    vote = future.result()
                    votes.append(vote)
                    print(f"[MultiModelVoter] {vote.model_name}: {'违规' if vote.is_violation else '合规'} (置信度: {vote.confidence:.2f})")
        else:
            # 串行执行
            for model_id in model_ids:
                vote = self._run_single_model(content, model_id, task_type)
                votes.append(vote)
                print(f"[MultiModelVoter] {vote.model_name}: {'违规' if vote.is_violation else '合规'} (置信度: {vote.confidence:.2f})")
        
        # 聚合投票结果
        result = self._aggregate_votes(votes, strategy)
        
        print(f"[MultiModelVoter] 最终结果: {'违规' if result.final_is_violation else '合规'} "
              f"(一致性: {result.consistency_score:.2f})")
        
        return result
    
    def _aggregate_votes(
        self,
        votes: List[ModelVote],
        strategy: VotingStrategy
    ) -> VotingResult:
        """
        聚合多个模型的投票结果
        
        参数:
            votes: 投票列表
            strategy: 聚合策略
            
        返回:
            VotingResult 聚合结果
        """
        # 过滤掉有错误的投票
        valid_votes = [v for v in votes if v.error is None]
        
        if not valid_votes:
            # 所有模型都失败了，返回默认结果
            return VotingResult(
                final_is_violation=False,
                final_violation_type=None,
                final_confidence=0.0,
                consistency_score=0.0,
                total_weight=0.0,
                violation_weight=0.0,
                compliant_weight=0.0,
                model_votes=votes,
                strategy=strategy,
                explanation="所有模型都执行失败，无法得出结论"
            )
        
        # 计算权重
        total_weight = sum(v.weight for v in valid_votes)
        violation_weight = sum(v.weight for v in valid_votes if v.is_violation)
        compliant_weight = sum(v.weight for v in valid_votes if not v.is_violation)
        
        # 计算一致性分数
        consistency_score = self._calculate_consistency(valid_votes)
        
        # 根据策略聚合结果
        if strategy == VotingStrategy.MAJORITY:
            final_is_violation = violation_weight > total_weight / 2
        elif strategy == VotingStrategy.WEIGHTED_AVERAGE:
            final_is_violation = violation_weight > compliant_weight
        elif strategy == VotingStrategy.UNANIMOUS:
            final_is_violation = all(v.is_violation for v in valid_votes)
        elif strategy == VotingStrategy.ANY:
            final_is_violation = any(v.is_violation for v in valid_votes)
        else:
            final_is_violation = violation_weight > compliant_weight
        
        # 确定违规类型（取权重最高的违规投票的类型）
        final_violation_type = None
        if final_is_violation:
            violation_votes = [v for v in valid_votes if v.is_violation and v.violation_type]
            if violation_votes:
                # 按权重*置信度排序，取最高的
                violation_votes.sort(key=lambda v: v.weight * v.confidence, reverse=True)
                final_violation_type = violation_votes[0].violation_type
        
        # 计算最终置信度（加权平均）
        final_confidence = 0.0
        if total_weight > 0:
            weighted_confidences = [
                v.confidence * v.weight * (1 if v.is_violation == final_is_violation else -0.5)
                for v in valid_votes
            ]
            final_confidence = min(1.0, max(0.0, 
                sum(max(0, c) for c in weighted_confidences) / total_weight
            ))
        
        # 生成解释
        explanation = self._generate_explanation(
            valid_votes, final_is_violation, strategy, consistency_score
        )
        
        return VotingResult(
            final_is_violation=final_is_violation,
            final_violation_type=final_violation_type,
            final_confidence=final_confidence,
            consistency_score=consistency_score,
            total_weight=total_weight,
            violation_weight=violation_weight,
            compliant_weight=compliant_weight,
            model_votes=votes,
            strategy=strategy,
            explanation=explanation
        )
    
    def _calculate_consistency(self, votes: List[ModelVote]) -> float:
        """
        计算模型一致性分数
        
        一致性分数 = 1 - (少数派权重 / 总权重)
        如果所有模型意见一致，一致性为1.0
        如果50/50分裂，一致性为0.5
        """
        if not votes:
            return 0.0
        
        total_weight = sum(v.weight for v in votes)
        if total_weight == 0:
            return 0.0
        
        violation_weight = sum(v.weight for v in votes if v.is_violation)
        compliant_weight = total_weight - violation_weight
        
        minority_weight = min(violation_weight, compliant_weight)
        
        return 1.0 - (minority_weight / total_weight)
    
    def _generate_explanation(
        self,
        votes: List[ModelVote],
        final_is_violation: bool,
        strategy: VotingStrategy,
        consistency: float
    ) -> str:
        """生成人类可读的解释"""
        violation_count = sum(1 for v in votes if v.is_violation)
        total_count = len(votes)
        
        strategy_names = {
            VotingStrategy.MAJORITY: "多数投票",
            VotingStrategy.WEIGHTED_AVERAGE: "加权平均",
            VotingStrategy.UNANIMOUS: "全票通过",
            VotingStrategy.ANY: "任意违规"
        }
        
        result_text = "违规" if final_is_violation else "合规"
        strategy_text = strategy_names.get(strategy, str(strategy))
        consistency_text = "高" if consistency > 0.8 else "中" if consistency > 0.5 else "低"
        
        explanation = (
            f"[多模型投票] {total_count}个模型参与投票，"
            f"{violation_count}个判定违规，{total_count - violation_count}个判定合规。"
            f"使用{strategy_text}策略，最终判定: {result_text}。"
            f"模型一致性: {consistency_text} ({consistency:.0%})"
        )
        
        return explanation


def create_multi_model_voter(
    api_key: Optional[str] = None,
    model_weights: Optional[Dict[str, float]] = None
) -> MultiModelVoter:
    """
    工厂函数：创建多模型投票器
    
    参数:
        api_key: OpenAI API密钥
        model_weights: 自定义模型权重
        
    返回:
        MultiModelVoter 实例
    """
    return MultiModelVoter(api_key=api_key, model_weights=model_weights)

