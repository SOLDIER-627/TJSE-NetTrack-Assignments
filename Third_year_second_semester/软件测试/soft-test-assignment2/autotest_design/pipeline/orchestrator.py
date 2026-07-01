"""
串联 FR 1.0 → 1.1 → 2.0 → 3.0 → 5.0 →（可选 7.0）→ 6.0 导出。

组员替换各阶段 stub 为真实实现；CLI 默认调用本模块。
LLM 集成：use_llm=True 时调用 resolve_llm_config() 获取配置并传递给各模块。
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Literal, Optional

from autotest_design.blackbox.generator import generate_blackbox
from autotest_design.export.csv_export import write_suite_csv
from autotest_design.export.json_export import write_suite_json
from autotest_design.io.loaders import load_requirements_from_csv, load_requirements_from_text_file, load_requirements_from_json
from autotest_design.llm.config import LLMConfig, resolve_llm_config
from autotest_design.llm.logger import logger, LogCategory, LogLevel
from autotest_design.llm.translator import translate_artifact_to_english
from autotest_design.models.testcase_model import TestSuiteArtifact
from autotest_design.optimize.suite_optimizer import optimize_suite_stub
from autotest_design.oracle.generator import synthesize_oracles
from autotest_design.review.session import ReviewSession
from autotest_design.risk.analyzer import analyze_risks
from autotest_design.structuring.parser import structure_requirements
from autotest_design.whitebox.model import build_login_whitebox_model, whitebox_model_to_dict

InputMode = Literal["text", "csv", "json"]
OutputLanguage = Literal["en", "zh"]


def run_pipeline_from_string(
    content: str,
    mode: InputMode,
    out_dir: Path,
    suite_name: str = "web_suite",
    use_llm: bool = True,
    output_language: OutputLanguage = "en",
) -> Path:
    """将用户粘贴的内容写入临时文件后走同一套流水线（供 Web/API 调用）。"""
    suffix = ".csv" if mode == "csv" else ".json" if mode == "json" else ".txt"
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        suffix=suffix,
        delete=False,
    ) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)
    try:
        return run_pipeline(
            tmp_path,
            out_dir,
            suite_name=suite_name,
            use_llm=use_llm,
            output_language=output_language,
        )
    finally:
        tmp_path.unlink(missing_ok=True)


def run_pipeline(
    input_path: Path,
    out_dir: Path,
    suite_name: str = "demo_suite",
    use_llm: bool = True,
    output_language: OutputLanguage = "en",
) -> Path:
    """运行完整流水线。

    Args:
        input_path: 需求文件路径（CSV 或 TXT）
        out_dir: 输出目录
        suite_name: 套件名称
        use_llm: 是否使用 LLM 增强（默认 True）
        output_language: 输出语言（en 时在流水线末尾调用 LLM 翻译滤网）

    Returns:
        输出的 JSON 文件路径
    """
    input_path = Path(input_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Resolve LLM config
    llm_config: Optional[LLMConfig] = None
    llm_used = False
    llm_model = None
    if use_llm:
        llm_config = resolve_llm_config()
        if llm_config:
            llm_used = True
            llm_model = llm_config.model
            logger.log(
                category=LogCategory.PIPELINE,
                level=LogLevel.INFO,
                message=f"LLM 模式启用: {llm_model}",
            )
        else:
            logger.log(
                category=LogCategory.PIPELINE,
                level=LogLevel.WARNING,
                message="LLM 未配置，使用规则模式",
            )
    else:
        logger.log(
            category=LogCategory.PIPELINE,
            level=LogLevel.INFO,
            message="规则模式（用户指定）",
        )

    suffix = input_path.suffix.lower()
    if suffix == ".csv":
        raw = load_requirements_from_csv(input_path)
    elif suffix == ".json":
        raw = load_requirements_from_json(input_path)
    else:
        raw = load_requirements_from_text_file(input_path)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message=f"加载需求: {len(raw)} 条",
    )

    # FR 1.1: 需求结构化
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="FR 1.1 需求结构化...",
    )
    structured = structure_requirements(raw, llm_config=llm_config)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message=f"结构化完成: {len(structured)} 条",
    )

    # FR 2.0: 风险分析
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="FR 2.0 风险分析...",
    )
    risks = analyze_risks(structured, llm_config=llm_config)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message=f"风险分析完成: {len(risks)} 条",
    )

    # FR 3.0: 黑盒用例生成
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="FR 3.0 黑盒用例生成...",
    )
    cases = generate_blackbox(structured, risks, llm_config=llm_config)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message=f"黑盒用例生成完成: {len(cases)} 条",
    )

    # FR 5.0: 测试预言合成
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="FR 5.0 测试预言合成...",
    )
    cases = synthesize_oracles(cases, structured, llm_config=llm_config)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="测试预言合成完成",
    )

    # FR 7.0: 套件优化
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="FR 7.0 套件优化...",
    )
    cases = optimize_suite_stub(cases, risks)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="套件优化完成",
    )

    # 白盒模型（保持算法实现）
    wb = build_login_whitebox_model()

    artifact = TestSuiteArtifact(
        name=suite_name,
        cases=cases,
        risks=risks,
        structured_requirements=structured,
        whitebox=whitebox_model_to_dict(wb),
        meta={
            "input": str(input_path),
            "whitebox_model_name": wb.name,
            "target_app": "login_system",
            "llm_used": llm_used,
            "llm_model": llm_model,
            "output_language": output_language,
        },
    )

    if output_language == "en":
        translation_config = llm_config or resolve_llm_config()
        if translation_config:
            artifact = translate_artifact_to_english(artifact, translation_config)
            cases = artifact.cases
            risks = artifact.risks
            structured = artifact.structured_requirements
        else:
            logger.log(
                category=LogCategory.PIPELINE,
                level=LogLevel.WARNING,
                message="English output requested but LLM is not configured; skipping translation",
            )

    json_path = out_dir / f"{suite_name}.json"
    csv_path = out_dir / f"{suite_name}.csv"
    write_suite_json(artifact, json_path)
    write_suite_csv(artifact, csv_path)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message=f"导出完成: {json_path.name}",
    )

    review = ReviewSession(
        coverage_items=[s.id for s in structured],
        strategies=[
            "equivalence_partitioning",
            "boundary_value_analysis",
            "decision_table",
            "state_transition_whitebox_full_state",
        ],
        cases=cases,
    )
    snapshot_path = out_dir / f"{suite_name}_review_snapshot.json"
    snapshot_path.write_text(
        json.dumps(review.export_review_snapshot(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message=f"流水线完成: {suite_name}",
    )

    return json_path
