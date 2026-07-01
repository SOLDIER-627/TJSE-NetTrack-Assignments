# LLM V1 基线记录（Order Checkout）

## 1. 记录信息

| 项目 | 内容 |
|---|---|
| 记录名称 | LLM V1 基线 |
| 记录日期 | 2026-04-15 |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 需求输入 | `docs/中等复杂案例-订单结算需求.md` |
| 模型 | `THUDM/GLM-4-9B-0414` |
| API 端点 | `https://api.siliconflow.cn/v1/chat/completions` |
| 工具脚本 | `llm_pipeline_tool.py` |

---

## 2. 本轮工件（Prompt / 生成用例 / 测试结果）

| 工件类型 | 文件路径 | 说明 |
|---|---|---|
| Prompt（V1） | `llm_tool_materials/generated_prompt_order_checkout.md` | 由 `prepare` 步骤生成，包含需求文档与模块源码 |
| LLM 原始输出（V1） | `llm_tool_materials/llm_output_order_checkout.md` | 由 `generate` 步骤生成，含结构化测试用例 |
| 生成测试脚本（V1） | `tests/test_order_checkout_llm.py` | 由 `build-tests` 生成 |
| 本文档 | `llm_tool_materials/LLM_V1_基线记录.md` | 汇总记录 |

---

## 3. Prompt（V1）

### 3.1 来源

- 来源文件：`llm_tool_materials/generated_prompt_order_checkout.md`
- 生成命令：

```powershell
python llm_pipeline_tool.py prepare `
  --module whitebox_target/order_checkout.py `
  --requirements-file "docs/中等复杂案例-订单结算需求.md" `
  --prompt-out llm_tool_materials/generated_prompt_order_checkout.md
```

### 3.2 Prompt 内容说明

V1 Prompt 结构包含：

1. 角色定义：专业白盒测试助手  
2. 任务目标：语句覆盖 + 分支覆盖  
3. 输出格式约束：JSON（`module/functions/test_cases/coverage_summary`）  
4. 输入上下文：  
   - 需求文档全文（订单结算规则）  
   - 被测模块代码全文（`order_checkout.py`）

> 备注：Prompt 全文较长（包含完整需求与代码），已保存在源文件中，作为可复现实验输入。

---

## 4. LLM 生成测试用例（V1）

### 4.1 来源

- 来源文件：`llm_tool_materials/llm_output_order_checkout.md`
- 生成命令：

```powershell
python llm_pipeline_tool.py generate `
  --prompt-in llm_tool_materials/generated_prompt_order_checkout.md `
  --env-file .env `
  --llm-output llm_tool_materials/llm_output_order_checkout.md `
  --timeout-seconds 180
```

### 4.2 生成结果概览

| 字段 | 值 |
|---|---|
| `module` | `whitebox_target.order_checkout` |
| 覆盖目标 | `statement_coverage_target=100%`、`branch_coverage_target=100%` |
| 函数粒度 | `_round2`、`normalize_items`、`calculate_subtotal`、`calculate_discount`、`calculate_shipping`、`checkout_order` |
| 生成测试总数 | 40（由 `pytest` 收集结果确认） |

### 4.3 典型问题（从原始输出中识别）

1. 输出并非严格 JSON（出现 tuple 等 Python 风格字面量）。  
2. 部分 `expected_exception` 或 `expected_output` 与真实业务规则不一致。  
3. 组合规则（折扣叠加、运费与免邮）的预期值存在推理偏差。  

> 备注：上述问题在后续测试执行阶段被验证为失败用例。

---

## 5. 测试执行结果（V1）

### 5.1 执行命令

```powershell
python -m pytest tests/test_order_checkout_llm.py -v
```

### 5.2 执行环境

| 项目 | 值 |
|---|---|
| 平台 | win32 |
| Python | 3.11.15（你的 `softtest-a1` 环境） |
| pytest | 7.4.0 |
| pluggy | 1.6.0 |
| plugins | cov-4.1.0 |

### 5.3 结果统计

| 指标 | 数值 |
|---|---:|
| 收集用例数 | 40 |
| 通过数 | 32 |
| 失败数 | 8 |
| 通过率 | 80.0% |

### 5.4 失败用例清单

| 失败用例 | 失败原因类型 | 说明 |
|---|---|---|
| `TestNormalizeItemsGenerated::test_tc_103` | 异常类型预期错误 | 期望 `TypeError`，实际 `ValueError` |
| `TestCalculateSubtotalGenerated::test_tc_202` | 输入约束误判 | `qty=0` 应触发 `ValueError`，却被当作有效输入 |
| `TestCalculateDiscountGenerated::test_tc_308` | 折扣计算错误 | 期望 15.0，实际 17.5 |
| `TestCalculateDiscountGenerated::test_tc_309` | 折扣策略误判 | 期望 15.0，实际 9.0 |
| `TestCalculateShippingGenerated::test_tc_402` | 运费计算错误 | 期望 22.0，实际 32.0 |
| `TestCalculateShippingGenerated::test_tc_403` | 运费计算错误 | 期望 42.0，实际 30.0 |
| `TestCheckoutOrderGenerated::test_tc_502` | 组合规则推理错误 | 折扣/免邮/风险标记与真实逻辑不符 |
| `TestCheckoutOrderGenerated::test_tc_504` | 免邮规则推理错误 | `remote + FREESHIP` 规则判断与实现不符 |

### 5.5 结果解读（V1 基线结论）

1. 自动化链路已打通（`prepare -> generate -> build-tests -> pytest`）。  
2. LLM V1 生成测试具备较高可执行性（80% 通过）。  
3. 主要问题集中在“复杂业务规则推理”和“异常类型精确匹配”。  
4. 该结果可作为 Prompt V2 改进前的基线，用于后续对比实验。  

---

## 6. 可复现命令清单（V1）

```powershell
# 1) 生成 Prompt
python llm_pipeline_tool.py prepare `
  --module whitebox_target/order_checkout.py `
  --requirements-file "docs/中等复杂案例-订单结算需求.md" `
  --prompt-out llm_tool_materials/generated_prompt_order_checkout.md

# 2) 调用 LLM 生成输出
python llm_pipeline_tool.py generate `
  --prompt-in llm_tool_materials/generated_prompt_order_checkout.md `
  --env-file .env `
  --llm-output llm_tool_materials/llm_output_order_checkout.md `
  --timeout-seconds 180

# 3) 生成 pytest 文件
python llm_pipeline_tool.py build-tests `
  --module whitebox_target/order_checkout.py `
  --llm-output llm_tool_materials/llm_output_order_checkout.md `
  --test-out tests/test_order_checkout_llm.py

# 4) 执行测试
python -m pytest tests/test_order_checkout_llm.py -v
```

---

## 7. 后续改进方向（V2）

| 改进点 | 目的 |
|---|---|
| 在 Prompt 中强约束“严格 JSON、禁止 tuple” | 降低解析和落地失败率 |
| 增加“规则自检”步骤（先推导后出用例） | 减少折扣/运费公式错误 |
| 增加“异常类型核对”约束 | 提升异常断言准确性 |
| 增加“边界与组合场景优先级”指令 | 提升复杂规则覆盖质量 |

