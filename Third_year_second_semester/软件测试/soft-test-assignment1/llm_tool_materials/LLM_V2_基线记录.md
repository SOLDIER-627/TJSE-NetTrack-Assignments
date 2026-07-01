# LLM V2 基线记录（订单结算模块）

## 1. 记录元信息

| 项目 | 内容 |
|---|---|
| 记录版本 | `LLM V2 Baseline` |
| 记录日期 | `2026-04-16` |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 测试文件 | `tests/test_order_checkout_llm_v2.py` |
| 结果来源 | 未人工修改 LLM 生成结果，直接 `build-tests` + `pytest` |
| 覆盖率口径 | `--cov=whitebox_target.order_checkout`（仅统计目标模块） |

---

## 2. 执行命令（可复现）

```powershell
python llm_pipeline_tool.py build-tests `
  --module whitebox_target/order_checkout.py `
  --llm-output llm_tool_materials/llm_output_order_checkout_v2.md `
  --test-out tests/test_order_checkout_llm_v2.py

python -m pytest tests/test_order_checkout_llm_v2.py -v `
  --cov=whitebox_target.order_checkout `
  --cov-branch `
  --cov-report=term-missing
```

---

## 3. V2 执行结果摘要

| 指标 | 数值 | 备注 |
|---|---:|---|
| Collected | 58 | 用例总数 |
| Passed | 43 | 通过数 |
| Failed | 15 | 失败数 |
| 通过率 | 74.1% | `43 / 58` |
| 语句覆盖率（Cover） | 77% | 仅 `order_checkout.py` |
| Stmts / Miss | 113 / 21 | 缺失语句较多 |
| Branch / BrPart | 66 / 14 | 分支部分覆盖较多 |
| Missing 行 | `42, 50, 53, 56, 58, 61, 63, 66, 79-86, 108, 112, 148, 150, 152` | 来自 pytest-cov 输出 |

---

## 4. V2 失败用例分类

| 类别 | 失败数 | 代表用例 | 问题特征 |
|---|---:|---|---|
| 输入结构不符合生成器约定 | 5 | `TC_101`, `TC_201`, `TC_202`, `TC_204`, `TC_205` | `input` 不是参数字典，生成测试时变成 `input_args={}`，导致函数缺少 `items` 参数 |
| 折扣规则预期错误 | 2 | `TC_308`, `TC_310` | `NEWUSER15` 分支策略与 `HALF20` 阈值理解错误 |
| 运费公式预期错误 | 2 | `TC_403`, `TC_410` | 超重/加急运费计算错误 |
| 结算联动预期错误 | 6 | `TC_501`, `TC_502`, `TC_503`, `TC_505`, `TC_506`, `TC_507` | 折扣、免邮、总价、风险标签的联动预期不一致 |

---

## 5. V1 vs V2 对比（同口径：order_checkout）

> V1 数据来源：  
> `python -m pytest -p pytest_cov tests/test_order_checkout_llm.py -v --cov=whitebox_target.order_checkout --cov-branch --cov-report=term-missing`  
> 结果：`8 failed, 32 passed`，`Cover=94%`，`Miss=5`，`BrPart=5`。

| 维度 | V1 | V2 | 变化 | 结论 |
|---|---:|---:|---:|---|
| 用例总数 | 40 | 58 | +18 | 数量增加 |
| 通过数 | 32 | 43 | +11 | 绝对通过数增加 |
| 失败数 | 8 | 15 | +7 | 失败变多 |
| 通过率 | 80.0% | 74.1% | -5.9pp | 相对质量下降 |
| 语句覆盖率 | 94% | 77% | -17pp | 覆盖显著下降 |
| Miss（缺失语句） | 5 | 21 | +16 | 到达路径变少 |
| BrPart（部分分支） | 5 | 14 | +9 | 分支完整性变差 |

---

## 6. 进步性结论

| 维度 | 是否进步 | 说明 |
|---|---|---|
| 产出规模 | 是 | V2 生成了更多测试（58 条） |
| 流程可运行性 | 基本是 | `build-tests` 可生成 pytest 文件并可执行 |
| 用例有效性（Oracle 正确性） | 否 | 规则理解与计算预期错误增多 |
| 覆盖效果 | 否 | 从 94% 下降到 77% |
| 综合质量 | 否（退步） | V2 在“数量增加”的同时，准确性和覆盖率下降 |

**结论一句话：**  
V2 相比 V1 的主要进步是“规模更大”，但在“测试有效性与覆盖效果”上出现退步，暂不构成质量提升版本；更适合作为“AI 初稿仍需人工校验”的证据。

---

## 7. 可直接写入报告的分析段落

在 V2 轮次中，LLM 生成测试用例数量由 40 增至 58，表明模型在“测试枚举能力”上有所增强。然而，在未进行人工修订条件下，V2 的失败用例增至 15 条，且模块覆盖率从 94% 降至 77%。失败主要集中在三类：输入结构与生成器约定不一致、折扣与运费公式预期值错误、以及 `checkout_order` 组合规则的联动预期偏差。这说明 AI 生成测试的主要瓶颈不在“生成数量”，而在“测试预言（oracle）正确性”与“可执行结构一致性”。因此，V2 应作为原始基线而非最终方案，后续需通过人工修订（V2.1）提升质量，再进行最终覆盖率与通过率对比。

---

## 8. 下一步（V2.1）建议

| 优先级 | 建议动作 | 预期收益 |
|---|---|---|
| P0 | 强制 `input` 字段一律为参数字典（如 `{"items": [...]}`） | 解决缺参类失败（5 条） |
| P0 | 统一 `expected_exception` 表达（`null` 或 `"ValueError"`） | 降低异常断言歧义 |
| P1 | 对折扣与运费用例加“公式回算”步骤 | 降低 oracle 错误 |
| P1 | 先修 `checkout_order` 6 条组合用例 | 直接提升通过率 |
| P2 | 再跑同口径覆盖率命令进行三轮对比（V1/V2/V2.1） | 形成完整改进证据链 |

