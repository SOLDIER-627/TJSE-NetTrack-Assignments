"""
FR 3.0 — ISO 29119-4 类技术标识（组员实现具体生成逻辑）。

至少三种：等价类、边界值、决策表。
"""

from enum import Enum


class BlackBoxTechnique(str, Enum):
    EQUIVALENCE_PARTITIONING = "equivalence_partitioning"
    BOUNDARY_VALUE_ANALYSIS = "boundary_value_analysis"
    DECISION_TABLE = "decision_table"
