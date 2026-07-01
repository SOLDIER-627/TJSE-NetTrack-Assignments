# V4-Lite 白盒指标统计

## 1. 元信息

| 项目 | 内容 |
|---|---|
| 生成时间 | `2026-04-16T17:15:40` |
| 目标模块 | `E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\whitebox_target\order_checkout.py` |
| 模块导入路径 | `whitebox_target.order_checkout` |
| 测试目标 | `tests/test_order_checkout_manual_baseline.py` |
| 统计口径 | `V4-Lite（条件/路径/d-u 为工程化近似口径）` |

---

## 2. 总体指标

| 指标 | 覆盖率 | 覆盖数 | 总数 |
|---|---:|---:|---:|
| 语句覆盖率 | 100.0% | 113 | 113 |
| 分支覆盖率 | 100.0% | 66 | 66 |
| 条件覆盖率（Lite） | 100.0% | 66 | 66 |
| 路径覆盖率（Basis Path Lite） | 81.25% | 39 | 48 |
| d-u覆盖率（Lite） | 94.64% | 106 | 112 |

---

## 3. 函数级明细

| 函数 | 圈复杂度 | 目标路径 | 已观测路径 | 条件结果覆盖 | d-u命中 |
|---|---:|---:|---:|---|---|
| `_round2` | 1 | 1 | 2 | 0/0 | 1/1 |
| `calculate_discount` | 12 | 12 | 8 | 14/14 | 21/23 |
| `calculate_shipping` | 13 | 13 | 10 | 20/20 | 18/20 |
| `calculate_subtotal` | 2 | 2 | 3 | 2/2 | 7/9 |
| `checkout_order` | 2 | 2 | 4 | 0/0 | 25/25 |
| `normalize_items` | 18 | 18 | 16 | 30/30 | 34/34 |

---

## 4. 口径说明（V4-Lite）

| 指标 | 口径说明 |
|---|---|
| 条件覆盖率（Lite） | 使用判定点（if/while/for）的分支结果命中率近似条件覆盖。 |
| 路径覆盖率（Lite） | 使用圈复杂度作为基础路径目标；以“单测粒度的执行签名”估计已观测路径。 |
| d-u覆盖率（Lite） | 基于函数内变量定义/使用的静态候选对与动态命中对做比例统计。 |
