# 第三方 / 历史代码副本

本目录存放从作业 1 仓库**复制**过来的可复用脚本，供 `autotest_design.whitebox` 等模块按需集成。

- `llm_pipeline_tool.py` — 原白盒 LLM 流水线（`prepare` / `plan-prompt` / `generate` / `build-tests`）。集成方式由组员在 `autotest_design/whitebox/` 中实现。

请勿修改本目录内文件作为唯一实现来源；建议在 `autotest_design` 内写适配层，便于符合 AutoTestDesign 的输入输出契约。
