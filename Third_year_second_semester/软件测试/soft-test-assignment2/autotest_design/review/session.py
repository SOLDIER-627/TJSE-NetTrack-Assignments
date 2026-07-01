"""
作业「主要内容」— 交互式审查会话。

支持：
- 覆盖项（CoverageItem）：需求 ID 或自定义覆盖目标
- 测试策略（TestStrategy）：等价类/边界值/决策表等
- 用例 CRUD：添加/修改/删除测试用例
- 修改历史：记录所有变更轨迹
- 审查报告：导出完整的审查报告
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

from autotest_design.models.testcase_model import BlackBoxCase


@dataclass
class CoverageItem:
    """覆盖项：需求 ID 或自定义覆盖目标。"""
    id: str
    description: str
    source_requirement_id: Optional[str] = None
    category: str = "requirement"  # requirement, business_rule, edge_case, security
    status: str = "pending"  # pending, covered, partial, not_applicable

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "description": self.description,
            "source_requirement_id": self.source_requirement_id,
            "category": self.category,
            "status": self.status,
        }


@dataclass
class TestStrategy:
    """测试策略：使用的测试技术。"""
    id: str
    name: str
    target_coverage_items: list[str] = field(default_factory=list)
    rationale: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "target_coverage_items": self.target_coverage_items,
            "rationale": self.rationale,
        }


@dataclass
class ModificationRecord:
    """修改记录：追踪变更历史。"""
    timestamp: str
    action: str  # add, update, delete
    target_type: str  # case, coverage_item, strategy
    target_id: str
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "action": self.action,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "details": self.details,
        }


@dataclass
class ReviewSession:
    """内存中的审查会话；支持 CRUD 操作和审查报告导出。"""

    coverage_items: list[str] = field(default_factory=list)  # 兼容旧格式
    strategies: list[str] = field(default_factory=list)  # 兼容旧格式
    cases: list[BlackBoxCase] = field(default_factory=list)
    designer_notes: list[str] = field(default_factory=list)

    # 扩展数据模型
    coverage_items_detailed: list[CoverageItem] = field(default_factory=list)
    strategies_detailed: list[TestStrategy] = field(default_factory=list)
    modification_history: list[ModificationRecord] = field(default_factory=list)

    def _record_modification(self, action: str, target_type: str, target_id: str, details: dict[str, Any] = None):
        """记录修改历史。"""
        record = ModificationRecord(
            timestamp=datetime.now().isoformat(),
            action=action,
            target_type=target_type,
            target_id=target_id,
            details=details or {},
        )
        self.modification_history.append(record)

    # === 覆盖项 CRUD ===

    def add_coverage_item(self, description: str, source_requirement_id: str = None, category: str = "requirement") -> CoverageItem:
        """添加覆盖项。"""
        item_id = f"COV-{uuid.uuid4().hex[:8]}"
        item = CoverageItem(
            id=item_id,
            description=description,
            source_requirement_id=source_requirement_id,
            category=category,
        )
        self.coverage_items_detailed.append(item)
        self.coverage_items.append(item_id)  # 兼容旧格式
        self._record_modification("add", "coverage_item", item_id, {"description": description})
        return item

    def update_coverage_item(self, item_id: str, **kwargs) -> bool:
        """更新覆盖项。"""
        for item in self.coverage_items_detailed:
            if item.id == item_id:
                old_values = {}
                for k, v in kwargs.items():
                    if hasattr(item, k):
                        old_values[k] = getattr(item, k)
                        setattr(item, k, v)
                self._record_modification("update", "coverage_item", item_id, {"changes": old_values})
                return True
        return False

    def remove_coverage_item(self, item_id: str) -> bool:
        """删除覆盖项。"""
        for i, item in enumerate(self.coverage_items_detailed):
            if item.id == item_id:
                self.coverage_items_detailed.pop(i)
                if item_id in self.coverage_items:
                    self.coverage_items.remove(item_id)
                self._record_modification("delete", "coverage_item", item_id)
                return True
        return False

    # === 策略 CRUD ===

    def add_strategy(self, name: str, target_coverage_items: list[str] = None, rationale: str = "") -> TestStrategy:
        """添加测试策略。"""
        strategy_id = f"STR-{uuid.uuid4().hex[:8]}"
        strategy = TestStrategy(
            id=strategy_id,
            name=name,
            target_coverage_items=target_coverage_items or [],
            rationale=rationale,
        )
        self.strategies_detailed.append(strategy)
        self.strategies.append(name)  # 兼容旧格式
        self._record_modification("add", "strategy", strategy_id, {"name": name})
        return strategy

    def update_strategy(self, strategy_id: str, **kwargs) -> bool:
        """更新测试策略。"""
        for strategy in self.strategies_detailed:
            if strategy.id == strategy_id:
                old_values = {}
                for k, v in kwargs.items():
                    if hasattr(strategy, k):
                        old_values[k] = getattr(strategy, k)
                        setattr(strategy, k, v)
                self._record_modification("update", "strategy", strategy_id, {"changes": old_values})
                return True
        return False

    def remove_strategy(self, strategy_id: str) -> bool:
        """删除测试策略。"""
        for i, strategy in enumerate(self.strategies_detailed):
            if strategy.id == strategy_id:
                removed = self.strategies_detailed.pop(i)
                if removed.name in self.strategies:
                    self.strategies.remove(removed.name)
                self._record_modification("delete", "strategy", strategy_id)
                return True
        return False

    # === 用例 CRUD ===

    def add_case(self, case: BlackBoxCase) -> None:
        """添加测试用例。"""
        self.cases.append(case)
        self._record_modification("add", "case", case.id, {"title": case.title})

    def update_case(self, case_id: str, **kwargs) -> bool:
        """更新测试用例。"""
        for case in self.cases:
            if case.id == case_id:
                old_values = {}
                for k, v in kwargs.items():
                    if hasattr(case, k):
                        old_values[k] = getattr(case, k)
                        setattr(case, k, v)
                self._record_modification("update", "case", case_id, {"changes": old_values})
                return True
        return False

    def remove_case(self, case_id: str) -> bool:
        """删除测试用例。"""
        for i, case in enumerate(self.cases):
            if case.id == case_id:
                self.cases.pop(i)
                self._record_modification("delete", "case", case_id)
                return True
        return False

    # === 兼容旧 API ===

    def apply_case_patch(self, case_id: str, patch: dict[str, Any]) -> bool:
        """占位 API：按 id 合并 patch 到用例。返回是否找到。"""
        return self.update_case(case_id, **patch)

    # === 导出 ===

    def export_review_snapshot(self) -> dict[str, Any]:
        """导出审查快照（兼容旧格式）。"""
        return {
            "coverage_items": self.coverage_items,
            "strategies": self.strategies,
            "designer_notes": self.designer_notes,
            "case_ids": [c.id for c in self.cases],
        }

    def export_review_report(self) -> dict[str, Any]:
        """导出完整审查报告。"""
        # 计算覆盖率统计
        covered_items = set()
        for case in self.cases:
            for req_id in (case.traces_to_requirement_ids or []):
                covered_items.add(req_id)

        coverage_stats = {
            "total_coverage_items": len(self.coverage_items_detailed),
            "covered": len([item for item in self.coverage_items_detailed if item.status == "covered"]),
            "pending": len([item for item in self.coverage_items_detailed if item.status == "pending"]),
            "partial": len([item for item in self.coverage_items_detailed if item.status == "partial"]),
            "not_applicable": len([item for item in self.coverage_items_detailed if item.status == "not_applicable"]),
        }

        # 按技术统计用例
        technique_stats = {}
        for case in self.cases:
            tech = case.technique
            technique_stats[tech] = technique_stats.get(tech, 0) + 1

        return {
            "summary": {
                "total_cases": len(self.cases),
                "total_coverage_items": len(self.coverage_items_detailed),
                "total_strategies": len(self.strategies_detailed),
                "coverage_stats": coverage_stats,
                "technique_stats": technique_stats,
            },
            "coverage_items": [item.to_dict() for item in self.coverage_items_detailed],
            "strategies": [s.to_dict() for s in self.strategies_detailed],
            "cases": [
                {
                    "id": c.id,
                    "technique": c.technique,
                    "title": c.title,
                    "traces_to_requirement_ids": c.traces_to_requirement_ids,
                }
                for c in self.cases
            ],
            "modification_history": [r.to_dict() for r in self.modification_history],
            "designer_notes": self.designer_notes,
        }

    def to_json(self) -> str:
        """导出为 JSON 字符串。"""
        return json.dumps(self.export_review_report(), ensure_ascii=False, indent=2)
