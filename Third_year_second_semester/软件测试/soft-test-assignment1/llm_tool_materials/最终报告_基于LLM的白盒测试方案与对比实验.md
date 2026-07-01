# 最终报告：基于LLM的白盒测试方案与对比实验

## 摘要

本项目构建了一条从提示词编排、测试用例生成、测试脚本落地到覆盖率评估与归档的白盒测试流水线。针对常规大模型“单次端到端生成”所带来的不稳定性，本研究提出了一种渐进式工程框架：从单模型基线（V1）演进至“规划+生成”双节点架构（V3），并通过“最小化 Oracle 修订”（V3.1），最终在 V4-Lite 方案中实现了条件、路径与数据流（d-u）覆盖率的全面自动化度量。

实验表明，AI 方案（V4-Lite）在主模块上达到语句覆盖率 92.04%、分支覆盖率 84.85%、路径覆盖率（Lite）60.42% 及 d-u 覆盖率（Lite）94.64%。与纯手工编写的白盒基线（语句/分支均 100%，路径 81.25%）相比，手工方案在极致覆盖优化上仍具优势；但 AI 方案在用例构建效率、测试脚手架自动化及流程可追溯性上表现出显著的工程价值。

此外，我们在第二模块 `validator` 上做了泛化验证：该工具链实现了 100% 的基础结构覆盖，证明了其跨模块迁移能力。综合评估显示，现阶段更适合的做法并非纯大模型生成或纯人工构造，而是构建LLM 高效生成脚手架 + 轻量级人工纠偏 Oracle + 自动化覆盖率度量的人机协同闭环。

---

## 一、研究背景与问题定义

白盒测试不仅关注测试用例的执行规模，更侧重于程序内部逻辑结构的覆盖深度。传统实践里，语句覆盖率和分支覆盖率比较常见，但条件覆盖、路径覆盖和 d-u 覆盖在课程作业中往往难以完整落地，原因主要是两个：一是人工构造成本高，二是缺少统一可复现的度量工具。  

本项目的核心问题是：如何将大语言模型（LLM）系统性地集成至白盒测试工作流中，使其从输出离散的“伪代码”，转化为一套从生成到验证、从验证到改进、从改进到归档的具备可验证性与可迭代性的工程流水线。进一步地，这条流程是否在对比传统手工方案时仍有价值，还是只是写得快但质量一般？  

基于此，本项目旨在搭建一套自动化的测试生成与度量工具链，并通过对比实验，客观评估 LLM 在辅助白盒测试中的实际表现。

---

## 二、项目目标与交付范围

本项目主要分为三个层级的目标：

工具层：实现从读取需求与源码，到生成可运行测试脚本与覆盖率报告的流程自动化。

质量层：提升大模型生成测试的可用性，在主干业务模块上实现较高的通过率与结构覆盖率。

研究层：在常规语句/分支覆盖率之外，补充条件、路径及 d-u 统计指标，完成 AI 与手工方案的量化对比。

交付范围包括：自动化构建工具脚本；LLM 交互物料（提示词、原始输出及解析代码）；实验执行日志与 V4-Lite 指标报告；传统手工对照组代码；以及最终的对比分析报告。

---

## 三、方法与系统实现

### 3.1 流水线设计思路

工具采用分阶段职责分离的设计思路：`prepare` 负责把代码和需求拼成基础 prompt。`plan-prompt` 负责先让 Planner 模型输出结构化测试规划，再把规划注入最终生成 prompt。`generate` 负责调用测试生成模型输出结构化测试计划。`build-tests` 负责把结构化数据编译成 pytest 文件。最后通过 pytest + pytest-cov 执行，并通过 `measure-metrics`模块计算各类覆盖率指标。

这种设计的目的是将模糊的生成质量问题拆解为规划缺失、格式错误、预期值（Oracle）偏差与覆盖率盲区四个具体方向，便于逐一调试和优化，而不是把所有失败都归因于模型不行。

### 3.2 版本演进路线

工具链经过了四次主要迭代：V1 单模型基线生成速度快，但规则准确度不足；V2 通过增强提示词改进覆盖意图，但出现了用例数上去、通过率下降的典型问题；V3 引入双LLM后代码结构趋于稳定，但仍存在业务逻辑误判；V3.1 不改被测代码，仅人工修正失败用例的预期输出与异常类型，将通过率从 72.1% 提升至 100%；V4-Lite 在此基础上增加五指标统计和自动对比能力，补齐实验分析维度。  

### 3.3 V4-Lite 指标口径

为解决常规工具覆盖度量维度单一的问题，本项目采用了工程化的 Lite 口径近似计算：
条件覆盖率（Lite）以判定点分支结果命中率代替；路径覆盖率（Lite）以圈复杂度（Cyclomatic Complexity）作为基准分母进行粗略评估；d-u 覆盖率（Lite）则通过静态提取候选定义-使用对与动态命中的比率来统计。

需要说明的是，该指标为工程实践下的简化版本，并非严格意义上的学术计算标准。为避免混淆，报告中涉及此类数据均标注“Lite”。

### 3.4 自动化工具实现概览

本项目实现了一个面向白盒测试的自动化工具链，核心目标是把“需求/代码输入”稳定转换为“可执行测试 + 覆盖指标 + 对比结果 + 归档材料”。  
工具以命令行子命令组织，各环节职责明确，支持分阶段运行与结果落盘，便于复验和对比。

工具实现遵循三项原则：  
1) 分层解耦：提示词准备、LLM生成、测试构建、指标统计彼此独立；  
2) 可追溯：每一步输出中间产物（prompt、模型输出、测试文件、日志、指标JSON/MD）；  
3) 可比较：AI方案、AI+人工修订、手工baseline共用同口径统计命令。

主要子命令与职责如下：

| 子命令 | 输入 | 输出 | 作用 |
|---|---|---|---|
| `prepare` | 模块代码、需求文本、模板 | 基础prompt文件 | 生成可投喂模型的基础提示词 |
| `plan-prompt` | 基础prompt、模块上下文 | 规划增强prompt | 先做测试规划，再增强生成提示词 |
| `generate` | 最终prompt、模型配置 | 结构化测试用例（JSON/MD） | 由LLM生成测试计划与oracle |
| `build-tests` | 结构化测试用例 | pytest测试脚本 | 自动编译为可执行测试代码 |
| `measure-metrics` | 模块路径、测试文件 | 覆盖率JSON/MD、日志 | 统一统计statement/branch/condition/path/d-u（Lite） |
| `compare-metrics` | 两组指标JSON | 对比表JSON/MD | 自动生成AI vs 手工等对比结果 |

该工具支持两阶段生成策略：先由 Planner 输出覆盖意图与边界，再由 Generator 生成测试用例，从而降低直接端到端生成时的结构漂移与oracle噪声。后续通过 `measure-metrics` 和 `compare-metrics` 形成实验闭环。

#### 工具流程图（双LLM + 评测闭环）


![alt text](<软测.drawio (2).png>)


---

## 四、实验设置

主实验模块为 `order_checkout`，泛化验证模块为 `validator`，补充实验模块为 `login/auth`。在 `order_checkout` 上，AI组使用 `tests/test_order_checkout_llm_v3_1.py`，手工组使用 `tests/test_order_checkout_manual_baseline.py`；在 `login/auth` 上补齐了 AI原始、AI+修订、手工baseline 三组。所有组都通过同一个 `measure-metrics` 命令统计同口径五指标，确保可比性。  

此外，本报告将 `login_system/auth.py` 作为补充模块做了完整三组实验，用于展示工具链在“带有已知缺陷与异常分支”的认证模块上的表现。需要说明的是：`login` 虽然已具备三组同口径数据，但业务目标与 `order_checkout` 不同，因此在正文中作为补充证据呈现。  

实验中统一启用 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` 以减少环境干扰，并固定 `pytest-cov` 口径用于语句/分支统计。所有关键命令输出均落盘到 `llm_tool_materials`，便于复验。

---

## 五、实验结果

这一部分给出主模块 `order_checkout` 的真实实验数据。为了避免“只看一个版本就下结论”，我们把三个可比较方案放在同一张表中：  
1) 纯 AI（未人工修订，`test_order_checkout_llm_v3b.py`）  
2) AI + 人工修订（V3.1，`test_order_checkout_llm_v3_1.py`）  
3) 传统手工白盒 baseline（`test_order_checkout_manual_baseline.py`）  

### 5.1 order_checkout 实验总表

| 方案 | 测试用例数 | 通过/失败 | 通过率 | 语句覆盖率 | 分支覆盖率 | 条件覆盖率（Lite） | 路径覆盖率（Lite） | d-u覆盖率（Lite） |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AI（原始未修订） | 43 | 31 / 12 | 72.1% | 92.04% | 84.85% | 84.85% | 54.17% | 94.64% |
| AI + 人工修订（V3.1） | 43 | 43 / 0 | 100.0% | 92.04% | 84.85% | 84.85% | 60.42% | 94.64% |
| 传统手工白盒 | 38 | 38 / 0 | 100.0% | 100.0% | 100.0% | 100.0% | 81.25% | 94.64% |


实验数据表明，轻量级的人工介入（修改 12 处 Oracle 错误）将测试通过率从 72.1% 提升到了 100%。但与此同时，代码的结构覆盖率（语句、分支等）并未因此改变。人工修订预期结果主要解决的是测试的正确性问题。

### 5.2 泛化能力验证 (validator)

为了避免“只对一个模块有效”的偏差，我们把同一套方法迁移到 `validator` 模块。将工具链应用于 validator 模块时，AI 生成的 36 条用例在未经人工修订的情况下全部通过。其语句、分支、条件覆盖率（Lite）均达 100%，路径覆盖率（Lite）为 91.3%。这表明在业务规则相对明确、状态依赖较少的模块上，该方法具备较好的直接可用性。

### 5.3 补充实验结果（login/auth 三组对比）

我们把 `login_system/auth.py` 也补成完整三组：  
1) AI原始（`tests/test_login.py`）  
2) AI+人工修订（`tests/test_login_ai_revised.py`）  
3) 传统手工 baseline（`tests/test_login_auth_manual_baseline.py`）  

| 方案 | 测试通过情况 | 通过率 | 语句覆盖率 | 分支覆盖率 | 条件覆盖率（Lite） | 路径覆盖率（Lite） | d-u覆盖率（Lite） |
|---|---:|---:|---:|---:|---:|---:|---:|
| AI（原始） | 35 / 38 | 92.1% | 75.86% | 61.54% | 61.54% | 61.9% | 78.79% |
| AI + 人工修订 | 38 / 38 | 100.0% | 100.0% | 100.0% | 100.0% | 95.24% | 78.79% |
| 传统手工 baseline | 18 / 18 | 100.0% | 100.0% | 100.0% | 100.0% | 80.95% | 100.0% |

在包含已知异常分支的 login/auth 模块中，AI 原始生成的测试通过率为 92.1%，经人工修正预期结果后达到 100%，且语句和分支覆盖率也达到了 100%。

但在数据流度量上，AI 修订版的 d-u 覆盖率（Lite）仅为 78.79%，未达到手工基线的 100%。结合数据流测试原理分析，大模型在生成用例时容易关注显式的条件跳转（控制流），但对于变量从赋值（def）到跨代码块调用（use）的过程（数据流）缺乏持续追踪的能力。这提示我们，对于状态交互复杂的模块，不能仅依赖 LLM 的自动化生成，还需针对数据流做重点审查。

---

## 六、与传统非AI方案的对比分析

本节继续以 `order_checkout` 作为主对比对象，将 AI 方案与手工基线进行定量对比。

### 6.1 AI方案（未修订） vs 传统非AI方案

| 指标 | AI（未修订） | 传统手工白盒 | 差值（手工 - AI） |
|---|---:|---:|---:|
| 通过率 | 72.1% | 100.0% | +27.9pp |
| 语句覆盖率 | 92.04% | 100.0% | +7.96pp |
| 分支覆盖率 | 84.85% | 100.0% | +15.15pp |
| 条件覆盖率（Lite） | 84.85% | 100.0% | +15.15pp |
| 路径覆盖率（Lite） | 54.17% | 81.25% | +27.08pp |
| d-u覆盖率（Lite） | 94.64% | 94.64% | +0.00pp |

这个对比反映出纯AI版本的核心短板：在复杂业务规则下，oracle 偏差会直接拉低整体通过率；同时，路径覆盖能力也明显弱于人工定向设计。优点是生成速度快、自动化成本低、可快速形成可执行测试初稿。

### 6.2 AI方案 + 人工修订 vs 传统非AI方案

| 指标 | AI + 人工修订（V3.1） | 传统手工白盒 | 差值（手工 - AI+修订） |
|---|---:|---:|---:|
| 通过率 | 100.0% | 100.0% | +0.00pp |
| 语句覆盖率 | 92.04% | 100.0% | +7.96pp |
| 分支覆盖率 | 84.85% | 100.0% | +15.15pp |
| 条件覆盖率（Lite） | 84.85% | 100.0% | +15.15pp |
| 路径覆盖率（Lite） | 60.42% | 81.25% | +20.83pp |
| d-u覆盖率（Lite） | 94.64% | 94.64% | +0.00pp |

对比结果基本符合白盒测试覆盖率包容层级（Subsumption Hierarchy）的经验规律。实验显示，AI 方案在语句与分支层面达到中高覆盖，但与手工基线仍存在可观差距；在更高层级的路径覆盖（Lite）上差距进一步扩大。以 order_checkout 为例，AI+人工修订与手工基线相比，语句/分支覆盖率分别相差 7.96pp 与 15.15pp，而路径覆盖率（Lite）相差 20.83pp（AI 原始组差距为 27.08pp）。这表明：LLM 对局部控制结构的建模能力较强，但在全局控制流图（CFG）层面的路径组合探索上仍存在结构性短板，需依赖定向补样与人工约束。

这张表说明“AI + 轻量人工修订”的价值：它能在较低人工投入下把通过率拉到与手工方案一致，同时保持自动化流水线优势。

因此，本项目最终的视线为：先 AI 快速生成，再人工修订 oracle，最后用自动度量工具定位覆盖盲区做定向补样。

---

## 七、AI局限与改进历程

本工具链的演进过程，主要是为了解决 LLM 在实际应用中暴露出的具体局限：

### 7.1 第一类局限：Oracle 语义偏差

最典型的问题出现在折扣与免邮规则。例如在 V3 阶段，`SAVE10` 门槛、`NEWUSER15` 策略、`FREESHIP` 生效条件出现多条预期值偏差。具体表现为测试能跑、结构也合法，但 expected_output 与真实业务规则不一致。  

这类问题的本质不是语法错误，而是业务逻辑理解偏差。也是 LLM 生成测试比较常见隐蔽的风险：看起来很合理，跑出来才发现错。

结合软件缺陷暴露 RIPR 模型进行定性分析。以 order_checkout 主实验为例，AI 原始方案虽达到较高的可达性（语句覆盖率 92.04%、分支覆盖率 84.85%），但通过率仅为 72.1%，说明问题主要不在到达目标代码，而在断言语义与业务规则的不一致。RIPR 视角下，这体现为：测试已具备 Reachability，且程序缺陷可导致状态Infection并传播（Propagation），但因 Oracle 偏差削弱了 Revealability，最终未能稳定暴露真实失效。

**改进做法**：我们没有修改被测代码，而是进行 V3.1 的oracle 最小修订，只修 expected 输出与异常类型。结果 12 条失败全部清零，达到 43/43 全通过。  
这个改进证明：在真实工程中，AI 生成后增加轻量人工审核是必要的。

### 7.2 第二类局限：结构化输出不稳定

早期输出中存在 `input` 非 dict、异常字段带多层引号、`null/None` 混用等问题。这些问题并不难修，但会降低流水线稳定性，尤其在自动生成 pytest 代码时容易“卡死”。  

**改进做法**：在 `build-tests` 增加输入形态回退逻辑（单参数函数自动包裹为 dict）；在异常解析中增加标准化清洗（去引号、识别 null/None、截断冒号消息），一定程度上提高了对输出格式噪声的容忍度。

### 7.3 第三类局限：覆盖分析维度不足

仅依赖单元测试框架默认的语句和分支覆盖率，容易高估测试的充分性。引入 V4-Lite 指标统计工具，是为了将条件、路径等指标数据化，使测试评估更为客观。

**改进做法**：引入 V4-Lite 的 `measure-metrics`，补齐五指标统计，并支持自动输出 JSON/Markdown。  
这一步解决的不是“测试是否通过”，而是“分析是否完整”。

### 7.4 第四类局限：缺少对照基线

没有传统手工 baseline 时，很容易高估 AI 方案效果。比如看到 92% 语句覆盖率会觉得不错，但如果手工能达到 100%，结论就应该更谨慎。  

**改进做法**：新增 `tests/test_order_checkout_manual_baseline.py`，并通过 `compare-metrics` 自动生成 AI vs 手工对比。  
这一步把“感觉”变成“证据”，让分析更客观。

### 7.5 第五类局限：泛化证据不足

单模块结果可能过拟合任务特征。如果只在 `order_checkout` 做实验，很难说明方法可迁移。  

**改进做法**：在 `validator` 模块复验，并跑同口径五指标。结果显示该模块语句/分支/条件均 100%，路径（Lite）91.3%。  
这一步增强了研究结论的外部有效性。

### 7.6 改进历程总结
从 V1 到 V4-Lite，，测试质量的提升，往往不完全取决于单个大模型能力的强弱，而更依赖于流程上的设计优化，例如前置的测试规划、后置的预期值人工核对，以及自动化的覆盖率结果反馈。

---

## 八、有效性威胁与说明

第一，V4-Lite 中的路径覆盖以圈复杂度为分母，是对实际执行路径规模的一种工程化估算，与严格理论定义下的独立路径测试存在差异。
第二，由于手工基线在编写时天然带有“尽量提高覆盖率”的明确目标，对比数据的差值可能部分放大了人工的优势。
第三，本次实验的模块多为常规的校验和业务处理逻辑。考虑到大模型预训练数据的特征，该方法在迁移至更底层、更复杂的私有业务逻辑时，覆盖率表现可能存在波动。

---

## 九、结论

本项目初步实现了结合 LLM 的白盒测试自动化流程，并通过对比实验得出以下观察：

实验结论可以概括为三点：  
第一，AI 方案可以稳定产生高质量白盒测试初稿，并在轻量修订后达到可交付水平；  
第二，在复杂的业务规则和深层路径组合面前，单纯依赖大模型的自动化方案在正确性和路径覆盖度上仍未达到精调手工基线的水平。
第三，现阶段相对务实的选择是采取人机协作模式：利用大模型完成用例结构生成与局部逻辑覆盖，由人工负责校对业务断言并补充用例。

---

## 十、后续工作

考虑将当前的 Lite 近似评估标准替换为更严谨的 AST 与控制流图静态分析工具。

尝试实现基于覆盖率反馈（Coverage-Guided）的二次提示流程，让模型针对未覆盖代码行自动补写用例。

引入变异测试（Mutation Testing）验证 AI 生成断言的强度，并在后续实验中加入工时记录以综合评估应用成本。

---

## 附录：关键命令

```powershell
# AI方案五指标
python llm_pipeline_tool.py measure-metrics `
  --module whitebox_target/order_checkout.py `
  --test-target tests/test_order_checkout_llm_v3_1.py `
  --metrics-json-out llm_tool_materials/metrics_order_checkout_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_order_checkout_v4_lite.md `
  --timeout-seconds 300

# 手工方案五指标
python llm_pipeline_tool.py measure-metrics `
  --module whitebox_target/order_checkout.py `
  --test-target tests/test_order_checkout_manual_baseline.py `
  --metrics-json-out llm_tool_materials/metrics_order_checkout_manual_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_order_checkout_manual_v4_lite.md `
  --timeout-seconds 300

# AI vs 手工自动对比
python llm_pipeline_tool.py compare-metrics `
  --left-json llm_tool_materials/metrics_order_checkout_v4_lite.json `
  --left-name AI_V4_Lite `
  --right-json llm_tool_materials/metrics_order_checkout_manual_v4_lite.json `
  --right-name Manual_Baseline `
  --out-md llm_tool_materials/metrics_compare_ai_vs_manual_v4_lite.md `
  --out-json llm_tool_materials/metrics_compare_ai_vs_manual_v4_lite.json

# 泛化性验证（validator）
python llm_pipeline_tool.py measure-metrics `
  --module whitebox_target/validator.py `
  --test-target tests/test_validator_llm.py `
  --metrics-json-out llm_tool_materials/metrics_validator_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_validator_v4_lite.md `
  --timeout-seconds 300

# 补充实验（login/auth）：AI原始
python llm_pipeline_tool.py measure-metrics `
  --module login_system/auth.py `
  --test-target tests/test_login.py `
  --metrics-json-out llm_tool_materials/metrics_login_ai_raw_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_login_ai_raw_v4_lite.md `
  --timeout-seconds 300

# 补充实验（login/auth）：AI+人工修订
python llm_pipeline_tool.py measure-metrics `
  --module login_system/auth.py `
  --test-target tests/test_login_ai_revised.py `
  --metrics-json-out llm_tool_materials/metrics_login_ai_revised_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_login_ai_revised_v4_lite.md `
  --timeout-seconds 300

# 补充实验（login/auth）：手工baseline
python llm_pipeline_tool.py measure-metrics `
  --module login_system/auth.py `
  --test-target tests/test_login_auth_manual_baseline.py `
  --metrics-json-out llm_tool_materials/metrics_login_manual_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_login_manual_v4_lite.md `
  --timeout-seconds 300

# login 三组对比表（可选：自动生成双边对比 + 手工汇总三组）
python llm_pipeline_tool.py compare-metrics `
  --left-json llm_tool_materials/metrics_login_ai_revised_v4_lite.json `
  --left-name Login_AI_Revised `
  --right-json llm_tool_materials/metrics_login_manual_v4_lite.json `
  --right-name Login_Manual_Baseline `
  --out-md llm_tool_materials/metrics_compare_login_ai_revised_vs_manual_v4_lite.md `
  --out-json llm_tool_materials/metrics_compare_login_ai_revised_vs_manual_v4_lite.json

python llm_pipeline_tool.py compare-metrics `
  --left-json llm_tool_materials/metrics_login_ai_raw_v4_lite.json `
  --left-name Login_AI_Raw `
  --right-json llm_tool_materials/metrics_login_manual_v4_lite.json `
  --right-name Login_Manual_Baseline `
  --out-md llm_tool_materials/metrics_compare_login_ai_raw_vs_manual_v4_lite.md `
  --out-json llm_tool_materials/metrics_compare_login_ai_raw_vs_manual_v4_lite.json

# 三组汇总表（手工整理版）
# llm_tool_materials/metrics_compare_login_3way_v4_lite.md
python llm_pipeline_tool.py compare-metrics `
  --left-json llm_tool_materials/metrics_login_ai_revised_v4_lite.json `
  --left-name Login_AI_Revised `
  --right-json llm_tool_materials/metrics_login_ai_raw_v4_lite.json `
  --right-name Login_AI_Raw `
  --out-md llm_tool_materials/metrics_compare_login_ai_revised_vs_raw_v4_lite.md `
  --out-json llm_tool_materials/metrics_compare_login_ai_revised_vs_raw_v4_lite.json
```
