from pathlib import Path

from autotest_design.pipeline.orchestrator import run_pipeline


def test_run_pipeline_csv(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    sample = root / "data" / "sample_requirements.csv"
    json_path = run_pipeline(sample, tmp_path, suite_name="smoke")
    assert json_path.exists()
    assert (tmp_path / "smoke.csv").exists()
