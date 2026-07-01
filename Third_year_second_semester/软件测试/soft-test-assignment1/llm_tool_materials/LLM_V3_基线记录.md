# LLM V3 基线记录（双LLM流程，订单结算模块）

## 1. 记录元信息

| 项目 | 内容 |
|---|---|
| 记录版本 | `LLM V3 Baseline (Dual-LLM)` |
| 记录日期 | `2026-04-16` |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 流程模式 | `LLM-A Planner -> LLM-B Test Generator -> build-tests -> pytest` |
| 是否人工修改LLM输出 | 否（本轮保持“原始生成”） |
| 覆盖率统计口径 | 仅统计目标模块：`--cov=whitebox_target.order_checkout` |

---

## 2. 执行命令（可复现）

```powershell
python llm_pipeline_tool.py plan-prompt `
  --module whitebox_target/order_checkout.py `
  --requirements-file "docs/中等复杂案例-订单结算需求.md" `
  --planner-template llm_tool_materials/templates/plan_prompt_template.md `
  --plan-out llm_tool_materials/llm_plan_order_checkout_v1b.md `
  --prompt-out llm_tool_materials/generated_prompt_order_checkout_v3b.md `
  --env-file .env `
  --temperature 0.1 `
  --max-tokens 4096 `
  --timeout-seconds 180

python llm_pipeline_tool.py generate `
  --prompt-in llm_tool_materials/generated_prompt_order_checkout_v3b.md `
  --env-file .env `
  --llm-output llm_tool_materials/llm_output_order_checkout_v3b.md `
  --temperature 0.1 `
  --max-tokens 8192 `
  --timeout-seconds 300

python llm_pipeline_tool.py build-tests `
  --module whitebox_target/order_checkout.py `
  --llm-output llm_tool_materials/llm_output_order_checkout_v3b.md `
  --test-out tests/test_order_checkout_llm_v3b.py

$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
python -m pytest -p pytest_cov tests/test_order_checkout_llm_v3b.py -v `
  --cov=whitebox_target.order_checkout `
  --cov-branch `
  --cov-report=term-missing
```

---

## 3. V3 基线结果摘要

| 指标 | 数值 | 备注 |
|---|---:|---|
| Collected | 43 | 用例总数 |
| Passed | 31 | 通过数 |
| Failed | 12 | 失败数 |
| 通过率 | 72.1% | `31 / 43` |
| Cover（语句覆盖率） | 89% | 仅 `order_checkout.py` |
| Stmts / Miss | 113 / 9 | 较 V2 明显改善 |
| Branch / BrPart | 66 / 10 | 分支部分覆盖仍可继续优化 |
| Missing 行 | `42, 63, 68, 81, 83, 85->40, 108, 148, 150, 152` | 来自 pytest-cov 输出 |

---

## 4. 失败分类（V3）

| 类别 | 数量 | 代表用例 | 说明 |
|---|---:|---|---|
| 异常类型预期错误 | 2 | `TC_003`, `TC_035` | 代码实际抛 `ValueError`，用例预期写成 `TypeError` |
| 边界/校验规则预期错误 | 1 | `TC_010` | 合并后数量超过 99 应抛异常，预期误写为正常返回 |
| 折扣规则预期错误 | 3 | `TC_018`, `TC_020`, `TC_024` | `SAVE10` 阈值、`NEWUSER15` 策略、叠加计算存在偏差 |
| 结算联动预期错误 | 6 | `TC_034`, `TC_039`, `TC_040`, `TC_041`, `TC_042`, `TC_043` | 折扣/免邮/风险标签的组合预言不一致 |

---

## 5. V1 / V2 / V3 同口径对比（仅 order_checkout）

| 维度 | V1（单LLM） | V2（单LLM+增强Prompt） | V3（双LLM） | 结论 |
|---|---:|---:|---:|---|
| 用例总数 | 40 | 58 | 43 | V2 数量最多，V3 更紧凑 |
| 通过数 | 32 | 43 | 31 | 绝对通过数：V2 最高 |
| 失败数 | 8 | 15 | 12 | 失败数：V1 最少，V3 低于 V2 |
| 通过率 | 80.0% | 74.1% | 72.1% | 通过率：V1 > V2 > V3 |
| 覆盖率（Cover） | 94% | 77% | 89% | 覆盖率：V1 最高，V3 明显优于 V2 |
| Miss | 5 | 21 | 9 | V3 相比 V2 明显减少未覆盖语句 |
| BrPart | 5 | 14 | 10 | V3 分支完整性优于 V2 |

---

## 6. 进步性分析（V2 -> V3）

| 维度 | V2 | V3 | 变化 |
|---|---:|---:|---:|
| 覆盖率 | 77% | 89% | +12pp（显著提升） |
| 失败数 | 15 | 12 | -3（减少） |
| Miss | 21 | 9 | -12（显著减少） |
| BrPart | 14 | 10 | -4（改善） |
| 通过率 | 74.1% | 72.1% | -2.0pp（略降） |

**结论：**  
V3 的主要价值是“结构化流程稳定 + 覆盖能力恢复”。虽然通过率略低于 V2，但 V3 在覆盖率、未覆盖语句、失败总数三个核心指标上均优于 V2，说明“双LLM + 约束化提示词”对测试有效性有正向作用。

---

## 7. 可直接放报告的总结段

在 V3 阶段，我们将测试用例生成流程从单阶段 LLM 扩展为双阶段 LLM（Prompt Planner + Test Generator）。实验表明，该架构在不进行人工修订的前提下，能够稳定完成从需求/代码到测试文件生成的端到端执行。与 V2 相比，V3 在目标模块上的语句覆盖率由 77% 提升至 89%，未覆盖语句由 21 行降至 9 行，失败用例由 15 条降至 12 条，体现了双阶段提示词编译机制在提升覆盖有效性方面的作用。与此同时，V3 通过率略低于 V2，说明 oracle 精度仍是后续改进重点，下一步可通过轻量规则校验与最小人工修订（V3.1）继续优化。

---

## 8. 下一步建议（V3.1）

| 优先级 | 动作 | 预期收益 |
|---|---|---|
| P0 | 修正 12 条失败用例的预期值（不改被测代码） | 直接提升通过率 |
| P0 | 在 Planner 中加入“异常类型映射表”约束 | 降低 `ValueError/TypeError` 误判 |
| P1 | 在 TestGen 输出前加“公式回算检查”提示 | 降低折扣与运费预言错误 |
| P1 | 增加条件覆盖与路径覆盖的结构化目标字段 | 强化白盒目标可度量性 |
| P2 | 产出 V3.1 与 V1/V2/V3 的最终对比页 | 支撑答辩展示与结论 |

