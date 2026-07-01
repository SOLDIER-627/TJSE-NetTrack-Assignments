"""Post-process pipeline output: translate user-facing text to English via LLM."""

from __future__ import annotations

import json
import re
from copy import deepcopy
from typing import Any, Optional

from autotest_design.models.requirements_model import StructuredRequirement
from autotest_design.models.risk_model import RiskRecord
from autotest_design.models.testcase_model import BlackBoxCase, TestSuiteArtifact

from .client import LLMClient
from .config import LLMConfig
from .logger import LogCategory, LogLevel, logger

_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")

SYSTEM_PROMPT = """\
You are a professional software testing translator.
Translate Chinese (or mixed Chinese/English) text into clear, natural English.

Rules:
- Preserve requirement IDs (REQ-001), case IDs, enum values, JSON keys, event names, and state names exactly
- Preserve numbers, units, operators, and technical tokens
- Keep list lengths identical; translate each item in arrays
- Do not add or remove fields
- Return ONLY valid JSON matching the input structure exactly
"""

USER_PROMPT_TEMPLATE = """\
Translate all human-readable string values in the following JSON to English.
Keep the JSON structure, keys, array lengths, and non-text identifiers unchanged.

Input JSON:
{payload}
"""


def contains_cjk(text: str) -> bool:
    return bool(text and _CJK_RE.search(text))


def _value_has_cjk(value: Any) -> bool:
    if isinstance(value, str):
        return contains_cjk(value)
    if isinstance(value, list):
        return any(_value_has_cjk(item) for item in value)
    if isinstance(value, dict):
        return any(_value_has_cjk(v) for v in value.values())
    return False


def _build_translation_payload(artifact_dict: dict[str, Any]) -> dict[str, Any]:
    payload: dict[str, Any] = {}

    structured = []
    for item in artifact_dict.get("structured_requirements", []):
        structured.append(
            {
                "id": item.get("id", ""),
                "text": item.get("text", ""),
                "inputs": item.get("inputs", []),
                "data_ranges": item.get("data_ranges", []),
                "conditions": item.get("conditions", []),
                "expected_actions": item.get("expected_actions", []),
                "notes": item.get("notes", ""),
            }
        )
    if structured:
        payload["structured_requirements"] = structured

    risks = []
    for item in artifact_dict.get("risks", []):
        risks.append(
            {
                "requirement_id": item.get("requirement_id", ""),
                "rationale": item.get("rationale", ""),
            }
        )
    if risks:
        payload["risks"] = risks

    cases = []
    for item in artifact_dict.get("cases", []):
        cases.append(
            {
                "id": item.get("id", ""),
                "title": item.get("title", ""),
                "steps": item.get("steps", []),
                "expected": item.get("expected", ""),
                "test_data": item.get("test_data", {}),
            }
        )
    if cases:
        payload["cases"] = cases

    whitebox = artifact_dict.get("whitebox")
    if isinstance(whitebox, dict):
        wb_payload: dict[str, Any] = {}
        if whitebox.get("coverage_criterion"):
            wb_payload["coverage_criterion"] = whitebox["coverage_criterion"]
        transitions = []
        for transition in whitebox.get("transitions", []):
            transitions.append(
                {
                    "source": transition.get("source", ""),
                    "target": transition.get("target", ""),
                    "event": transition.get("event", ""),
                    "guard": transition.get("guard", ""),
                }
            )
        if transitions:
            wb_payload["transitions"] = transitions
        sequences = []
        for sequence in whitebox.get("sequences", []):
            sequences.append(
                {
                    "name": sequence.get("name", ""),
                    "rationale": sequence.get("rationale", ""),
                }
            )
        if sequences:
            wb_payload["sequences"] = sequences
        if wb_payload:
            payload["whitebox"] = wb_payload

    return payload


def _apply_translation(artifact_dict: dict[str, Any], translated: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(artifact_dict)

    structured_by_id = {
        item.get("id"): item for item in translated.get("structured_requirements", []) if item.get("id")
    }
    for item in result.get("structured_requirements", []):
        source = structured_by_id.get(item.get("id"))
        if not source:
            continue
        for key in ("text", "inputs", "data_ranges", "conditions", "expected_actions", "notes"):
            if key in source:
                item[key] = source[key]

    risks_by_id = {
        item.get("requirement_id"): item
        for item in translated.get("risks", [])
        if item.get("requirement_id")
    }
    for item in result.get("risks", []):
        source = risks_by_id.get(item.get("requirement_id"))
        if source and "rationale" in source:
            item["rationale"] = source["rationale"]

    cases_by_id = {item.get("id"): item for item in translated.get("cases", []) if item.get("id")}
    for item in result.get("cases", []):
        source = cases_by_id.get(item.get("id"))
        if not source:
            continue
        for key in ("title", "steps", "expected", "test_data"):
            if key in source:
                item[key] = source[key]

    whitebox = result.get("whitebox")
    translated_wb = translated.get("whitebox")
    if isinstance(whitebox, dict) and isinstance(translated_wb, dict):
        if "coverage_criterion" in translated_wb:
            whitebox["coverage_criterion"] = translated_wb["coverage_criterion"]

        transitions_by_key = {
            (t.get("source"), t.get("event"), t.get("target")): t
            for t in translated_wb.get("transitions", [])
        }
        for transition in whitebox.get("transitions", []):
            key = (transition.get("source"), transition.get("event"), transition.get("target"))
            source = transitions_by_key.get(key)
            if source and "guard" in source:
                transition["guard"] = source["guard"]

        sequences_by_name = {s.get("name"): s for s in translated_wb.get("sequences", [])}
        for sequence in whitebox.get("sequences", []):
            source = sequences_by_name.get(sequence.get("name"))
            if not source:
                # Name itself may have been translated; fall back to index order
                continue
            if "name" in source:
                sequence["name"] = source["name"]
            if "rationale" in source:
                sequence["rationale"] = source["rationale"]

        # If names changed, align by index as a fallback
        translated_sequences = translated_wb.get("sequences", [])
        original_sequences = whitebox.get("sequences", [])
        if len(translated_sequences) == len(original_sequences):
            for idx, sequence in enumerate(original_sequences):
                source = translated_sequences[idx]
                if "name" in source:
                    sequence["name"] = source["name"]
                if "rationale" in source:
                    sequence["rationale"] = source["rationale"]

    return result


def translate_dict_to_english(data: dict[str, Any], llm_config: LLMConfig) -> dict[str, Any]:
    payload = _build_translation_payload(data)
    if not payload or not _value_has_cjk(payload):
        return data

    client = LLMClient(llm_config)
    user_prompt = USER_PROMPT_TEMPLATE.format(
        payload=json.dumps(payload, ensure_ascii=False, indent=2),
    )

    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="Translating pipeline output to English...",
    )

    translated = client.chat_json(SYSTEM_PROMPT, user_prompt, temperature=0.1, max_tokens=8192)
    if not isinstance(translated, dict):
        raise ValueError("Translation response must be a JSON object")

    result = _apply_translation(data, translated)
    logger.log(
        category=LogCategory.PIPELINE,
        level=LogLevel.INFO,
        message="Output translation to English completed",
    )
    return result


def artifact_from_dict(data: dict[str, Any]) -> TestSuiteArtifact:
    cases = [BlackBoxCase(**case) for case in data.get("cases", [])]
    risks = [RiskRecord(**risk) for risk in data.get("risks", [])]
    structured = [StructuredRequirement(**item) for item in data.get("structured_requirements", [])]
    return TestSuiteArtifact(
        name=data.get("name", "suite"),
        cases=cases,
        risks=risks,
        structured_requirements=structured,
        whitebox=data.get("whitebox"),
        meta=data.get("meta", {}),
    )


def translate_artifact_to_english(
    artifact: TestSuiteArtifact,
    llm_config: Optional[LLMConfig],
) -> TestSuiteArtifact:
    if llm_config is None:
        return artifact

    artifact_dict = artifact.to_dict()
    if not _value_has_cjk(_build_translation_payload(artifact_dict)):
        return artifact

    translated_dict = translate_dict_to_english(artifact_dict, llm_config)
    translated = artifact_from_dict(translated_dict)
    translated.meta = {
        **artifact.meta,
        "output_language": "en",
        "translated_to_english": True,
    }
    return translated


def translate_review_result(result: dict[str, Any], llm_config: Optional[LLMConfig]) -> dict[str, Any]:
    if llm_config is None:
        return result

    payload = {
        "suggestions": [
            {
                "type": item.get("type", ""),
                "target_id": item.get("target_id", ""),
                "description": item.get("description", ""),
                "severity": item.get("severity", ""),
            }
            for item in result.get("suggestions", [])
        ],
        "overall_assessment": result.get("overall_assessment", ""),
    }
    if not _value_has_cjk(payload):
        return result

    client = LLMClient(llm_config)
    user_prompt = USER_PROMPT_TEMPLATE.format(
        payload=json.dumps(payload, ensure_ascii=False, indent=2),
    )
    translated = client.chat_json(SYSTEM_PROMPT, user_prompt, temperature=0.1, max_tokens=4096)
    if not isinstance(translated, dict):
        return result

    suggestions = translated.get("suggestions", result.get("suggestions", []))
    overall = translated.get("overall_assessment", result.get("overall_assessment", ""))
    if not isinstance(suggestions, list):
        suggestions = result.get("suggestions", [])
    if not isinstance(overall, str):
        overall = str(overall)

    return {
        "suggestions": suggestions,
        "overall_assessment": overall,
    }
