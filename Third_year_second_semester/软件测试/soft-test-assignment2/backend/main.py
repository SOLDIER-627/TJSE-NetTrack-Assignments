"""
AutoTestDesign 演示后端：REST API + 可选托管前端静态资源（build 后单端口演示）。

开发演示（双端口）：
  uvicorn backend.main:app --reload --app-dir <ass2 根目录>

录制时：终端 1 启动本服务；终端 2 启动 frontend `npm run dev`，浏览器打开 Vite 地址。
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import APIRouter, FastAPI, File, HTTPException, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Thread pool for running sync pipeline in async context
_executor = ThreadPoolExecutor(max_workers=4)

# 保证可从仓库任意 cwd 启动：将 ass2 根目录加入 path
_ASS2_ROOT = Path(__file__).resolve().parents[1]
if str(_ASS2_ROOT) not in sys.path:
    sys.path.insert(0, str(_ASS2_ROOT))

from autotest_design.pipeline.orchestrator import (  # noqa: E402
    run_pipeline,
    run_pipeline_from_string,
)
from autotest_design.review.session import ReviewSession  # noqa: E402
from autotest_design.models.testcase_model import BlackBoxCase  # noqa: E402
from autotest_design.llm.config import resolve_llm_config
from autotest_design.llm.logger import logger, LogCategory, LogLevel  # noqa: E402
from autotest_design.llm.translator import translate_review_result

_OUT = _ASS2_ROOT / "out" / "web"

# 内存中的审查会话存储（生产环境应使用数据库）
_review_sessions: Dict[str, ReviewSession] = {}


def _rel_to_ass2(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(_ASS2_ROOT.resolve()))
    except ValueError:
        return str(path.resolve())


class RunBody(BaseModel):
    content: str = Field(..., description="需求全文：CSV、JSON 或纯文本")
    mode: str = Field("text", description="text、csv 或 json")
    suite_name: str = Field("demo", min_length=1, max_length=64)
    use_llm: bool = Field(True, description="是否使用 LLM 增强")
    output_language: str = Field("en", description="输出语言：en 或 zh")


class CasePatch(BaseModel):
    title: Optional[str] = None
    steps: Optional[list[str]] = None
    test_data: Optional[Dict[str, Any]] = None
    expected: Optional[str] = None
    traces_to_requirement_ids: Optional[list[str]] = None


class AddCaseBody(BaseModel):
    technique: str
    title: str
    steps: list[str] = []
    test_data: Dict[str, Any] = {}
    expected: str = ""
    traces_to_requirement_ids: list[str] = []


api = APIRouter(prefix="/api")


@api.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "service": "autotest-design"}


@api.post("/pipeline/run")
def pipeline_run(body: RunBody) -> Dict[str, Any]:
    mode = body.mode.lower().strip()
    if mode not in ("text", "csv", "json"):
        raise HTTPException(status_code=400, detail="mode must be text, csv, or json")

    output_language = body.output_language.lower().strip()
    if output_language not in ("en", "zh"):
        raise HTTPException(status_code=400, detail="output_language must be en or zh")

    safe_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in body.suite_name)[:64]
    _OUT.mkdir(parents=True, exist_ok=True)

    json_path = run_pipeline_from_string(
        body.content,
        mode,  # type: ignore[arg-type]
        _OUT,
        suite_name=safe_name,
        use_llm=body.use_llm,
        output_language=output_language,  # type: ignore[arg-type]
    )
    csv_path = json_path.with_suffix(".csv")
    snap_path = _OUT / f"{safe_name}_review_snapshot.json"

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    review: Dict[str, Any] = (
        json.loads(snap_path.read_text(encoding="utf-8")) if snap_path.exists() else {}
    )

    return {
        "suite_name": safe_name,
        "paths": {
            "json": _rel_to_ass2(json_path),
            "csv": _rel_to_ass2(csv_path) if csv_path.exists() else None,
        },
        "artifact": payload,
        "review_snapshot": review,
    }


@api.post("/pipeline/upload")
async def pipeline_upload(
    file: UploadFile = File(...),
    suite_name: str = "upload",
    use_llm: bool = True,
    output_language: str = "en",
) -> Dict[str, Any]:
    raw = (await file.read()).decode("utf-8", errors="replace")
    suffix = Path(file.filename or "").suffix.lower()
    mode = "csv" if suffix == ".csv" else "json" if suffix == ".json" else "text"
    body = RunBody(
        content=raw,
        mode=mode,
        suite_name=suite_name or "upload",
        use_llm=use_llm,
        output_language=output_language,
    )
    # Run sync pipeline in thread pool to avoid blocking the event loop
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, pipeline_run, body)


@api.get("/artifacts/download/{suite_name}/{kind}")
def download_artifact(suite_name: str, kind: str) -> FileResponse:
    if kind not in ("json", "csv"):
        raise HTTPException(status_code=400, detail="kind 必须是 json 或 csv")
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in suite_name)[:64]
    path = _OUT / f"{safe}.{kind}"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="文件不存在，请先生成套件")
    media = "application/json" if kind == "json" else "text/csv"
    return FileResponse(path, filename=path.name, media_type=media)


# === 审查 API ===

@api.post("/review/session")
def create_review_session(artifact_json: Dict[str, Any]) -> Dict[str, Any]:
    """创建审查会话。"""
    session_id = str(uuid.uuid4())[:8]

    # 从 artifact 中提取数据
    cases_data = artifact_json.get("cases", [])
    structured_reqs = artifact_json.get("structured_requirements", [])

    # 创建 BlackBoxCase 列表
    cases = []
    for c in cases_data:
        cases.append(BlackBoxCase(
            id=c.get("id", ""),
            technique=c.get("technique", "equivalence_partitioning"),
            title=c.get("title", ""),
            steps=c.get("steps", []),
            test_data=c.get("test_data", {}),
            expected=c.get("expected", ""),
            traces_to_requirement_ids=c.get("traces_to_requirement_ids", []),
        ))

    # 创建审查会话
    session = ReviewSession(
        coverage_items=[s.get("id", "") for s in structured_reqs],
        strategies=[
            "equivalence_partitioning",
            "boundary_value_analysis",
            "decision_table",
        ],
        cases=cases,
    )

    # 添加详细覆盖项
    for s in structured_reqs:
        session.add_coverage_item(
            description=s.get("text", "")[:100],
            source_requirement_id=s.get("id"),
            category="requirement",
        )

    _review_sessions[session_id] = session

    return {
        "session_id": session_id,
        "message": "审查会话已创建",
    }


@api.get("/review/session/{session_id}")
def get_review_session(session_id: str) -> Dict[str, Any]:
    """获取审查会话。"""
    if session_id not in _review_sessions:
        raise HTTPException(status_code=404, detail="会话不存在")

    session = _review_sessions[session_id]
    return session.export_review_report()


@api.put("/review/session/{session_id}/case/{case_id}")
def update_case(session_id: str, case_id: str, patch: CasePatch) -> Dict[str, Any]:
    """修改用例。"""
    if session_id not in _review_sessions:
        raise HTTPException(status_code=404, detail="会话不存在")

    session = _review_sessions[session_id]
    update_data = {k: v for k, v in patch.model_dump().items() if v is not None}

    if not session.update_case(case_id, **update_data):
        raise HTTPException(status_code=404, detail="用例不存在")

    return {"message": "用例已更新", "case_id": case_id}


@api.post("/review/session/{session_id}/case")
def add_case(session_id: str, body: AddCaseBody) -> Dict[str, Any]:
    """添加用例。"""
    if session_id not in _review_sessions:
        raise HTTPException(status_code=404, detail="会话不存在")

    session = _review_sessions[session_id]
    case_id = f"TC-{uuid.uuid4().hex[:8]}"

    case = BlackBoxCase(
        id=case_id,
        technique=body.technique,
        title=body.title,
        steps=body.steps,
        test_data=body.test_data,
        expected=body.expected,
        traces_to_requirement_ids=body.traces_to_requirement_ids,
    )

    session.add_case(case)

    return {"message": "用例已添加", "case_id": case_id}


@api.delete("/review/session/{session_id}/case/{case_id}")
def delete_case(session_id: str, case_id: str) -> Dict[str, Any]:
    """删除用例。"""
    if session_id not in _review_sessions:
        raise HTTPException(status_code=404, detail="会话不存在")

    session = _review_sessions[session_id]

    if not session.remove_case(case_id):
        raise HTTPException(status_code=404, detail="用例不存在")

    return {"message": "用例已删除", "case_id": case_id}


@api.post("/review/session/{session_id}/suggest")
def get_suggestions(session_id: str, use_llm: bool = True) -> Dict[str, Any]:
    """LLM 建议。"""
    if session_id not in _review_sessions:
        raise HTTPException(status_code=404, detail="会话不存在")

    session = _review_sessions[session_id]

    # 从用例中提取需求信息
    from autotest_design.models.requirements_model import StructuredRequirement
    from autotest_design.models.risk_model import RiskRecord
    from autotest_design.review.llm_suggest import get_review_suggestions
    from autotest_design.llm.config import resolve_llm_config

    # 构建简化的需求和风险数据
    req_ids = set()
    for case in session.cases:
        for rid in (case.traces_to_requirement_ids or []):
            req_ids.add(rid)

    requirements = [
        StructuredRequirement(
            id=rid,
            text=f"需求 {rid}",
            inputs=[],
            data_ranges=[],
            conditions=[],
            expected_actions=[],
        )
        for rid in req_ids
    ]

    risks = [
        RiskRecord(
            requirement_id=rid,
            risk_score=5.0,
            test_priority="medium",
            rationale="",
        )
        for rid in req_ids
    ]

    if not use_llm:
        return {
            "suggestions": [],
            "overall_assessment": "LLM 建议已禁用",
        }

    config = resolve_llm_config()
    if config is None:
        return {
            "suggestions": [],
            "overall_assessment": "未配置 LLM，无法生成建议",
        }

    result = get_review_suggestions(requirements, risks, session.cases, config)
    return translate_review_result(result, config)


@api.get("/review/session/{session_id}/report")
def get_review_report(session_id: str) -> Dict[str, Any]:
    """导出审查报告。"""
    if session_id not in _review_sessions:
        raise HTTPException(status_code=404, detail="会话不存在")

    session = _review_sessions[session_id]
    return session.export_review_report()


# === 日志 API ===

@api.get("/logs")
def get_logs(
    category: Optional[str] = None,
    level: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Dict[str, Any]:
    """查询日志。"""
    cat = LogCategory(category) if category else None
    lvl = LogLevel(level) if level else None
    logs = logger.get_logs(category=cat, level=lvl, limit=limit, offset=offset)
    return {"logs": logs, "total": len(logs)}


@api.get("/logs/stats")
def get_log_stats() -> Dict[str, Any]:
    """获取日志统计。"""
    return logger.get_stats()


@api.delete("/logs")
def clear_logs() -> Dict[str, str]:
    """清空日志。"""
    logger.clear()
    return {"message": "日志已清空"}


def create_app() -> FastAPI:
    app = FastAPI(title="AutoTestDesign API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            "http://127.0.0.1:4173",
            "http://localhost:4173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api)
    return app


app = create_app()
