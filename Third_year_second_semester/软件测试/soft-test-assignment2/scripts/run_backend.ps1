# 在 ass2 根目录启动 FastAPI（默认 http://127.0.0.1:8000 ）
Set-Location (Split-Path -Parent $PSScriptRoot)
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
