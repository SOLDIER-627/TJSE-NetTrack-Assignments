# LLM-Based White-Box Testing Framework and Comparative Experiments

## Abstract

This project constructed a white-box testing pipeline encompassing prompt orchestration, test case generation, test script implementation, coverage evaluation, and artifact archiving. To address the instability caused by conventional single-shot end-to-end generation by LLMs, this study proposes a progressive engineering framework: evolving from a single-model baseline (V1) to a dual-node architecture of "Planning + Generation" (V3), and adopting a "minimal oracle revision" approach (V3.1). Ultimately, it achieves comprehensive automated measurement of condition, path, and data-flow (d-u) coverage in the V4-Lite version.

Experiments show that the AI approach (V4-Lite) achieves 92.04% statement coverage, 84.85% branch coverage, 60.42% path coverage (Lite), and 94.64% d-u coverage (Lite) on the main module. Compared to the purely manual white-box baseline (100% statement and branch coverage, 81.25% path coverage), the manual approach still holds an advantage in extreme coverage optimization; however, the AI approach demonstrates significant engineering value in test case construction efficiency, test scaffolding automation, and process traceability.

Furthermore, we conducted generalization validation on a secondary module, `validator`: the toolchain achieved 100% basic structural coverage, proving its cross-module transferability. Comprehensive evaluation indicates that at the current stage, the most practical engineering strategy is neither purely LLM-based generation nor purely manual construction, but rather building a human-in-the-loop closed loop: "efficient LLM scaffold generation + lightweight manual oracle correction + automated coverage measurement".

---

## 1. Research Background and Problem Definition

White-box testing focuses not only on the execution scale of test cases but also on the coverage depth of the program's internal logical structure. In traditional practice, statement and branch coverage are relatively common, but condition, path, and d-u coverage are often difficult to fully implement in course assignments. This is primarily due to two reasons: first, the high cost of manual construction; second, the lack of unified, reproducible measurement tools.

The core problem of this project is how to systematically integrate LLMs into the white-box testing workflow, transforming them from outputting discrete "pseudo-code" into an engineering pipeline with verifiable and iterative capabilities—from generation to validation, validation to improvement, and improvement to archiving. Furthermore, does this pipeline still retain its value when compared to traditional manual approaches, or is it merely fast to write but of mediocre quality?

Based on this, the project aims to build an automated test generation and measurement toolchain, and through comparative experiments, objectively evaluate the actual performance of LLMs in assisting white-box testing.

---

## 2. Project Objectives and Deliverables

This project is divided into three levels of objectives:

**Tool Level:** Automate the process from reading requirements and source code to generating runnable test scripts and coverage reports.

**Quality Level:** Improve the usability of LLM-generated tests, achieving high pass rates and structural coverage on the main business modules.

**Research Level:** Beyond conventional statement/branch coverage, supplement condition, path, and d-u statistical metrics to complete a quantitative comparison between the AI and manual approaches.

Deliverables include: automated build tool scripts; LLM interaction artifacts (prompts, raw outputs, and parsed code); experiment execution logs and V4-Lite metric reports; traditional manual control group code; and the final comparative analysis report.

---

## 3. Methodology and System Implementation

### 3.1 Pipeline Design Strategy

The tool adopts a phased, responsibility-separated design approach: `prepare` is responsible for assembling the code and requirements into a base prompt. `plan-prompt` first lets a Planner model output a structured test plan, and then injects this plan into the final generation prompt. `generate` calls the test generation model to output structured test cases. `build-tests` compiles the structured data into pytest files. Finally, execution is handled via pytest + pytest-cov, and various coverage metrics are calculated through the `measure-metrics` module.

The purpose of this design is to decompose the ambiguous issue of "poor generation quality" into four specific directions: missing planning, formatting errors, oracle (expected value) deviations, and coverage blind spots. This facilitates step-by-step debugging and optimization, rather than attributing all failures simply to the model's incompetence.

### 3.2 Version Evolution

The toolchain underwent four main iterations. The V1 single-model baseline had fast generation speeds but lacked rule accuracy; V2 improved coverage intent through enhanced prompts but encountered the typical issue of increased case counts alongside decreased pass rates; V3 introduced dual LLMs, stabilizing the code structure, though business logic misjudgments remained; V3.1 involved no changes to the tested code, only manual correction of the expected outputs and exception types for failed cases, raising the pass rate from 72.1% to 100.0%; V4-Lite added five-metric statistics and automated comparison capabilities on this basis, completing the experimental analysis dimensions.

### 3.3 V4-Lite Metric Definitions

To address the single-dimensional nature of conventional coverage measurement tools, this project adopted engineering "Lite" approximations:
Condition Coverage (Lite) is approximated by the hit rate of decision point branch outcomes; Path Coverage (Lite) uses Cyclomatic Complexity as the baseline denominator for rough evaluation; d-u Coverage (Lite) is calculated via the ratio of statically extracted candidate definition-use pairs to dynamic hits.

It should be noted that these metrics are simplified versions for engineering practice and are not strictly academic calculation standards. To avoid confusion, all such data involved in the report are explicitly labeled "Lite".

### 3.4 Automated Tool Implementation Overview

This project implemented an automated toolchain oriented towards white-box testing. The core objective is to stably convert "requirements/code input" into "executable tests + coverage metrics + comparison results + archived materials".
The tool is organized by command-line subcommands, with clear responsibilities for each stage, supporting phased execution and result persistence to facilitate re-verification and comparison.

The tool implementation follows three principles:

1) Layered decoupling: prompt preparation, LLM generation, test construction, and metric statistics are mutually independent;
2) Traceability: every step outputs intermediate artifacts (prompts, model outputs, test files, logs, metric JSON/MD);
3) Comparability: the AI approach, AI + manual revision, and manual baseline share the exact same statistical commands under identical standards.

The main subcommands and responsibilities are as follows:

| Subcommand | Input | Output | Purpose |
|---|---|---|---|
| `prepare` | Module code, requirement text, templates | Base prompt file | Generate base prompts for model input |
| `plan-prompt` | Base prompt, module context | Plan-enhanced prompt | Perform test planning first, then enhance generation prompts |
| `generate` | Final prompt, model config | Structured test cases (JSON/MD) | Generate test plans and oracles via LLM |
| `build-tests` | Structured test cases | pytest test scripts | Automatically compile into executable test code |
| `measure-metrics` | Module path, test file | Coverage JSON/MD, logs | Unified statistics for statement/branch/condition/path/d-u (Lite) |
| `compare-metrics` | Two sets of metrics JSON | Comparison table JSON/MD | Auto-generate comparison results like AI vs. Manual |

The tool supports a two-stage generation strategy: the Planner first outputs coverage intent and boundaries, and then the Generator produces the test cases, thereby reducing structural drift and oracle noise during direct end-to-end generation. Subsequently, an experimental closed loop is formed via `measure-metrics` and `compare-metrics`.

![Dual-LLM pipeline](软测英文版.drawio.png)

---

## 4. Experimental Setup

The primary experiment module is `order_checkout`, the generalization validation module is `validator`, and the supplementary experiment module is `login/auth`. On `order_checkout`, the AI group used `tests/test_order_checkout_llm_v3_1.py`, and the manual group used `tests/test_order_checkout_manual_baseline.py`; on `login/auth`, three complete groups were established: raw AI, AI + revision, and manual baseline. All groups used the same `measure-metrics` command to calculate the five metrics under the same criteria, ensuring comparability.

Furthermore, this report utilized `login_system/auth.py` as a supplementary module to conduct a full three-group experiment, intended to demonstrate the toolchain's performance on an authentication module "with known defects and exception branches". It should be noted that while `login` already possesses three groups of data under the same criteria, its business objectives differ from `order_checkout`; therefore, it is presented as supplementary evidence in the main text.

During the experiments, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` was universally enabled to minimize environmental interference, and the `pytest-cov` standard was fixed for statement/branch statistics. All critical command outputs were saved to `llm_tool_materials` to facilitate re-verification.

---

## 5. Experimental Results

This section presents the actual experimental data for the main module, `order_checkout`. To avoid drawing conclusions based on a single version, we placed the three comparable approaches in a single table:

1) Pure AI (Unrevised, `test_order_checkout_llm_v3b.py`)
2) AI + Manual Revision (V3.1, `test_order_checkout_llm_v3_1.py`)
3) Traditional Manual White-Box Baseline (`test_order_checkout_manual_baseline.py`)

### 5.1 order_checkout Experiment Summary

| Scheme | Test Cases | Pass/Fail | Pass Rate | Statement Coverage | Branch Coverage | Condition Coverage (Lite) | Path Coverage (Lite) | d-u Coverage (Lite) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AI (Raw Unrevised) | 43 | 31 / 12 | 72.1% | 92.04% | 84.85% | 84.85% | 54.17% | 94.64% |
| AI + Manual Revision (V3.1) | 43 | 43 / 0 | 100.0% | 92.04% | 84.85% | 84.85% | 60.42% | 94.64% |
| Traditional Manual Baseline | 38 | 38 / 0 | 100.0% | 100.0% | 100.0% | 100.0% | 81.25% | 94.64% |

The experimental data indicates that lightweight manual intervention (modifying 12 oracle errors) raised the test pass rate from 72.1% to 100.0%. However, simultaneously, the structural coverage of the code (statement, branch, etc.) did not change as a result. Manual revision of expected results primarily addresses the correctness issue of the tests.

### 5.2 Generalization Validation (validator)

To avoid the bias of being "only effective on a single module", we migrated the same methodology to the `validator` module. When applying the toolchain to the `validator` module, the 36 test cases generated by AI all passed without manual revision. Its statement, branch, and condition coverage (Lite) all reached 100.0%, and the path coverage (Lite) was 91.3%. This indicates that this method possesses good direct usability on modules with relatively clear business rules and fewer state dependencies.

### 5.3 Supplementary Experimental Results (login/auth Three-Group Comparison)

We also completed the full three groups for `login_system/auth.py`:

1) AI Raw (`tests/test_login.py`)
2) AI + Manual Revision (`tests/test_login_ai_revised.py`)
3) Traditional Manual Baseline (`tests/test_login_auth_manual_baseline.py`)

| Scheme | Pass/Total | Pass Rate | Statement Coverage | Branch Coverage | Condition Coverage (Lite) | Path Coverage (Lite) | d-u Coverage (Lite) |
|---|---:|---:|---:|---:|---:|---:|---:|
| AI (Raw) | 35 / 38 | 92.1% | 75.86% | 61.54% | 61.54% | 61.9% | 78.79% |
| AI + Manual Revision | 38 / 38 | 100.0% | 100.0% | 100.0% | 100.0% | 95.24% | 78.79% |
| Traditional Manual Baseline | 18 / 18 | 100.0% | 100.0% | 100.0% | 100.0% | 80.95% | 100.0% |

In the login/auth module containing known exception branches, the raw AI-generated test pass rate was 92.1%. After manual correction of expected results, it reached 100.0%, and both statement and branch coverage also hit 100.0%.

However, regarding data-flow metrics, the d-u coverage (Lite) of the AI-revised version was only 78.79%, failing to reach the 100.0% of the manual baseline. Analyzing this alongside data-flow testing principles, LLMs tend to focus on explicit conditional jumps (control flow) when generating test cases, but lack the capability to continuously track the process of variables from assignment (def) to cross-block invocation (use) (data flow). This suggests that for modules with complex state interactions, one cannot rely solely on automated LLM generation; targeted reviews of data flows are still necessary.

---

## 6. Comparative Analysis with Traditional Non-AI Approaches

This section continues to use `order_checkout` as the primary comparison subject, quantitatively comparing the AI approach with the manual baseline.

### 6.1 AI Approach (Unrevised) vs. Traditional Non-AI Approach

| Metric | AI (Unrevised) | Traditional Manual Baseline | Difference (Manual - AI) |
|---|---:|---:|---:|
| Pass Rate | 72.1% | 100.0% | +27.9pp |
| Statement Coverage | 92.04% | 100.0% | +7.96pp |
| Branch Coverage | 84.85% | 100.0% | +15.15pp |
| Condition Coverage (Lite) | 84.85% | 100.0% | +15.15pp |
| Path Coverage (Lite) | 54.17% | 81.25% | +27.08pp |
| d-u Coverage (Lite) | 94.64% | 94.64% | +0.00pp |

This comparison reflects the core shortcoming of the pure AI version: under complex business rules, oracle deviations directly drag down the overall pass rate; meanwhile, path coverage capability is notably weaker than manually targeted designs. The advantages are fast generation speed, low automation costs, and the rapid formation of an executable preliminary test draft.

### 6.2 AI Approach + Manual Revision vs. Traditional Non-AI Approach

| Metric | AI + Manual Revision (V3.1) | Traditional Manual Baseline | Difference (Manual - AI+Revision) |
|---|---:|---:|---:|
| Pass Rate | 100.0% | 100.0% | +0.00pp |
| Statement Coverage | 92.04% | 100.0% | +7.96pp |
| Branch Coverage | 84.85% | 100.0% | +15.15pp |
| Condition Coverage (Lite) | 84.85% | 100.0% | +15.15pp |
| Path Coverage (Lite) | 60.42% | 81.25% | +20.83pp |
| d-u Coverage (Lite) | 94.64% | 94.64% | +0.00pp |

The comparison results largely conform to the empirical rule of the Subsumption Hierarchy in white-box testing coverage. Experiments show that the AI approach achieves medium-to-high coverage at the statement and branch levels but still exhibits a considerable gap compared to the manual baseline; this gap widens further at the higher level of path coverage (Lite). Taking `order_checkout` as an example, compared to the manual baseline, the AI + manual revision approach differed by 7.96pp and 15.15pp in statement and branch coverage respectively, while path coverage (Lite) differed by 20.83pp (the gap for the raw AI group was 27.08pp). This indicates that LLMs possess strong modeling capabilities for local control structures but still have structural shortcomings in exploring path combinations at the global Control Flow Graph (CFG) level, requiring targeted test augmentation and manual constraints.

This table illustrates the value of "AI + lightweight manual revision": it can raise the pass rate to align with the manual approach using minimal manual effort, while maintaining the advantages of the automated pipeline.

Therefore, the final perspective of this project is: rapid generation via AI first, followed by manual oracle revision, and finally using automated measurement tools to locate coverage blind spots for targeted test augmentation.

---

## 7. AI Limitations and Improvement Process

The evolution process of this toolchain is primarily aimed at addressing the specific limitations exposed by LLMs in practical applications:

### 7.1 Category 1: Oracle Semantic Deviation

The most typical issues appeared in discount and free-shipping rules. For example, during the V3 stage, multiple expected value deviations occurred for the `SAVE10` threshold, `NEWUSER15` strategy, and `FREESHIP` activation conditions. Specifically, the tests could run, and the structures were valid, but the `expected_output` was inconsistent with real business rules.

The nature of such problems is not a syntax error, but a misunderstanding of business logic. It is also a common and hidden risk in LLM-generated tests: they look reasonable, but errors are only discovered upon execution.

Conducting a qualitative analysis integrating the software defect exposure RIPR model: taking the `order_checkout` main experiment as an example, although the raw AI approach achieved high reachability (statement coverage 92.04%, branch coverage 84.85%), the pass rate was only 72.1%. This indicates the main problem lies not in reaching the target code, but in the inconsistency between assertion semantics and business rules. From the RIPR perspective, this manifests as: the test has achieved reachability, and program defects can lead to state infection and propagation, but oracle deviation weakens revealability, ultimately failing to stably expose actual faults.

**Improvement Strategy**: We did not modify the tested code, but instead performed a minimal oracle revision in V3.1, only correcting expected outputs and exception types. As a result, all 12 failures were eliminated, achieving a 43/43 full pass.
This improvement proves: in real engineering, adding lightweight manual review after AI generation is necessary.

### 7.2 Category 2: Unstable Structured Output

Early outputs contained issues such as `input` not being a dict, exception fields with multiple layers of quotes, and mixed use of `null/None`. These issues are not hard to fix but reduce pipeline stability, making it prone to pipeline breakdowns, especially when automatically generating pytest code.

**Improvement Strategy**: Added fallback logic for input formats in `build-tests` (automatically wrapping single-parameter functions into dicts); added standardized cleaning in exception parsing (removing quotes, identifying null/None, truncating colon messages), which increased tolerance for output formatting noise to a certain extent.

### 7.3 Category 3: Insufficient Coverage Analysis Dimensions

Relying solely on default statement and branch coverage from unit testing frameworks easily overestimates test sufficiency. Introducing the V4-Lite metric statistics tool is to digitize metrics like conditions and paths, making test evaluation more objective.

**Improvement Strategy**: Introduced `measure-metrics` in V4-Lite, supplementing the five-metric statistics and supporting automated JSON/Markdown output.
This step solves not "whether the test passes", but "whether the analysis is complete".

### 7.4 Category 4: Lack of Control Baselines

Without a traditional manual baseline, it is easy to overestimate the effectiveness of the AI approach. For instance, seeing 92% statement coverage might seem good, but if manual effort can achieve 100%, conclusions should be more cautious.

**Improvement Strategy**: Added `tests/test_order_checkout_manual_baseline.py` and automatically generated AI vs. manual comparisons via `compare-metrics`.
This step turns "feelings" into "evidence", making the analysis more objective.

### 7.5 Category 5: Insufficient Evidence of Generalization

Single-module results might overfit task characteristics. If experiments are only conducted on `order_checkout`, it's hard to prove transferability.

**Improvement Strategy**: Re-verified on the `validator` module, running the same five metrics. Results showed statement/branch/condition coverage on this module were all 100%, and path (Lite) was 91.3%.
This step enhanced the external validity of the research conclusions.

### 7.6 Summary of Improvements

From V1 to V4-Lite, the improvement in test quality often depends not entirely on the strength of a single large model's capabilities, but rather on process design optimizations, such as preliminary test planning, subsequent manual verification of expected values, and automated coverage result feedback.

---

## 8. Threats to Validity

First, the path coverage in V4-Lite uses cyclomatic complexity as the denominator, which is an engineering estimation of the actual execution path scale and differs from independent path testing under strict theoretical definitions.
Second, because the manual baseline inherently carried the explicit goal of maximizing coverage during its creation, the difference in comparison data might partially magnify the manual advantage.
Third, the modules in this experiment are mostly standard validation and business processing logic. Considering the characteristics of LLM pre-training data, the coverage performance of this method may fluctuate when migrated to lower-level, more complex private business logic.

---

## 9. Conclusion

This project has preliminarily implemented an automated white-box testing workflow integrated with LLMs, and reached the following observations through comparative experiments:

The experimental conclusions can be summarized in three points:
First, the AI approach can stably generate high-quality initial drafts of white-box tests, reaching deliverable standards after lightweight revisions;
Second, when facing complex business rules and deep path combinations, automation schemes relying solely on LLMs still fail to reach the level of fine-tuned manual baselines in correctness and path coverage;
Third, the relatively pragmatic choice at this stage is to adopt a human-AI collaboration model: utilize LLMs to complete test case structure generation and local logic coverage, while humans are responsible for proofreading business assertions and supplementing test cases.

---

## 10. Future Work

Consider replacing the current Lite approximation evaluation standards with more rigorous AST and Control Flow Graph (CFG) static analysis tools.

Attempt to implement a secondary prompting process based on Coverage-Guided feedback, allowing the model to automatically write supplementary test cases targeted at uncovered lines of code.

Introduce Mutation Testing to verify the strength of AI-generated assertions, and incorporate work-hour recording in future experiments to comprehensively evaluate application costs.


