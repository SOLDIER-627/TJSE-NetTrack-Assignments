from pathlib import Path

from autotest_design.pipeline.orchestrator import run_pipeline_from_string


def test_run_pipeline_from_string_csv(tmp_path: Path) -> None:
    csv = "id,text\nA1,first\nB2,second\n"
    p = run_pipeline_from_string(csv, "csv", tmp_path, suite_name="s1")
    assert p.exists()
    assert (tmp_path / "s1.csv").exists()
