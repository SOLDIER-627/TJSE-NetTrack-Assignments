# V4-Lite 指标对比（AI vs 手工）

## 1. 对比对象

| 项目 | 内容 |
|---|---|
| 左侧方案 | `AI_V4_Lite` |
| 右侧方案 | `Manual_Baseline` |
| 左侧模块 | `E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\whitebox_target\order_checkout.py` |
| 右侧模块 | `E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\whitebox_target\order_checkout.py` |

---

## 2. 总体指标对比

| 指标 | AI_V4_Lite | Manual_Baseline | 差值（右-左, pp） |
|---|---:|---:|---:|
| 语句覆盖率 | 92.04% | 100.0% | 7.96 |
| 分支覆盖率 | 84.85% | 100.0% | 15.15 |
| 条件覆盖率（Lite） | 84.85% | 100.0% | 15.15 |
| 路径覆盖率（Lite） | 60.42% | 81.25% | 20.83 |
| d-u覆盖率（Lite） | 94.64% | 94.64% | 0.0 |

---

## 3. 统计口径

| 指标 | 口径说明 |
|---|---|
| 条件覆盖率（Lite） | 判定点分支结果命中率近似条件覆盖。 |
| 路径覆盖率（Lite） | 以圈复杂度作目标路径，按单测执行签名估计观测路径。 |
| d-u覆盖率（Lite） | 静态候选 def-use 对 与 动态命中对 的比例。 |
