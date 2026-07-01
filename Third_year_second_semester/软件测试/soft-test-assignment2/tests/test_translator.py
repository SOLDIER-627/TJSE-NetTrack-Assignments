from autotest_design.llm.translator import (
    _apply_translation,
    _build_translation_payload,
    contains_cjk,
    translate_artifact_to_english,
)
from autotest_design.models.requirements_model import StructuredRequirement
from autotest_design.models.risk_model import RiskRecord
from autotest_design.models.testcase_model import BlackBoxCase, TestSuiteArtifact


def test_contains_cjk() -> None:
    assert contains_cjk("用户登录")
    assert not contains_cjk("User login")


def test_build_translation_payload_only_includes_text_fields() -> None:
    artifact = {
        "structured_requirements": [
            {
                "id": "REQ-001",
                "text": "用户注册",
                "inputs": ["用户名"],
                "data_ranges": [],
                "conditions": [],
                "expected_actions": [],
                "notes": "",
            }
        ],
        "risks": [
            {
                "requirement_id": "REQ-001",
                "risk_score": 8.0,
                "test_priority": "high",
                "rationale": "涉及安全",
            }
        ],
        "cases": [
            {
                "id": "TC-001",
                "technique": "equivalence_partitioning",
                "title": "有效用户名",
                "steps": ["输入用户名"],
                "expected": "登录成功",
                "test_data": {"username": "alice"},
                "traces_to_requirement_ids": ["REQ-001"],
            }
        ],
    }

    payload = _build_translation_payload(artifact)
    assert payload["structured_requirements"][0]["text"] == "用户注册"
    assert "risk_score" not in payload["risks"][0]
    assert "technique" not in payload["cases"][0]


def test_apply_translation_preserves_ids_and_enums() -> None:
    artifact = {
        "structured_requirements": [{"id": "REQ-001", "text": "原文", "inputs": [], "data_ranges": [], "conditions": [], "expected_actions": [], "notes": ""}],
        "risks": [{"requirement_id": "REQ-001", "risk_score": 8.0, "test_priority": "high", "rationale": "原文"}],
        "cases": [{"id": "TC-001", "technique": "equivalence_partitioning", "title": "原文", "steps": ["步骤"], "expected": "预期", "test_data": {}, "traces_to_requirement_ids": ["REQ-001"]}],
    }
    translated = {
        "structured_requirements": [{"id": "REQ-001", "text": "Original text", "inputs": [], "data_ranges": [], "conditions": [], "expected_actions": [], "notes": ""}],
        "risks": [{"requirement_id": "REQ-001", "rationale": "Security related"}],
        "cases": [{"id": "TC-001", "title": "Valid username", "steps": ["Enter username"], "expected": "Login succeeds", "test_data": {}}],
    }

    result = _apply_translation(artifact, translated)
    assert result["structured_requirements"][0]["text"] == "Original text"
    assert result["risks"][0]["test_priority"] == "high"
    assert result["cases"][0]["technique"] == "equivalence_partitioning"


def test_translate_artifact_to_english_without_llm_is_noop() -> None:
    artifact = TestSuiteArtifact(
        name="demo",
        structured_requirements=[StructuredRequirement(id="REQ-001", text="用户注册")],
        risks=[RiskRecord(requirement_id="REQ-001", risk_score=5.0, test_priority="medium", rationale="风险")],
        cases=[BlackBoxCase(id="TC-001", technique="equivalence_partitioning", title="标题", expected="预期")],
    )
    assert translate_artifact_to_english(artifact, None) is artifact
