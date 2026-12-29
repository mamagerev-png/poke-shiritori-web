from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"
RUNS_DIR = Path(os.environ.get("RUNS_DIR", str(BASE_DIR / "runs")))
RUNS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Pokémon Shiritori Solver API")

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

JOBS: dict[str, dict[str, Any]] = {}


class JobCreateRequest(BaseModel):
    input_file: str = Field(default="pokemons.jsonl", min_length=1)
    overrides_file: str | None = Field(default="reading_overrides.json")
    start_pokemon: str | None = Field(default=None)
    max_rounds: int = Field(default=100, ge=1, le=2000)
    time_per_round: float = Field(default=5.0, ge=0.5, le=120.0)
    workers: int = Field(default=4, ge=1, le=32)
    expand_choonpu: bool = True
    devoice_dakuten: bool = False
    forbid_same_species: bool = False


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _resolve_data_path(filename: str) -> Path:
    candidate = (DATA_DIR / filename).resolve()
    data_root = DATA_DIR.resolve()
    if candidate != data_root and data_root not in candidate.parents:
        raise ValueError("Invalid data file path")
    return candidate


def _result_path(job_id: str) -> Path:
    return RUNS_DIR / f"{job_id}.json"


def _run_solver_job(job_id: str, req_dict: dict[str, Any]) -> None:
    job = JOBS[job_id]
    job["status"] = "running"
    job["started_at"] = _now_iso()

    try:
        input_path = _resolve_data_path(req_dict["input_file"])
        if not input_path.exists():
            raise FileNotFoundError(f"入力ファイルが見つかりません: {req_dict['input_file']}")

        overrides_path: Path | None = None
        if req_dict.get("overrides_file"):
            p = _resolve_data_path(req_dict["overrides_file"])
            if p.exists():
                overrides_path = p

        start_pokemon = (req_dict.get("start_pokemon") or "").strip() or None

        try:
            import solve_shiritori  # type: ignore
        except ImportError as exc:
            raise RuntimeError("solve_shiritori.py が見つかりません") from exc

        if hasattr(solve_shiritori, "solve_job"):
            try:
                result_data = solve_shiritori.solve_job(
                    input_path=input_path,
                    overrides_path=overrides_path,
                    start_pokemon=start_pokemon,
                    max_rounds=req_dict["max_rounds"],
                    time_per_round=req_dict["time_per_round"],
                    workers=req_dict["workers"],
                    expand_choonpu=req_dict["expand_choonpu"],
                    devoice_dakuten=req_dict["devoice_dakuten"],
                    forbid_same_species=req_dict["forbid_same_species"],
                )
            except TypeError:
                # 既存の solve_job が start_pokemon 引数に未対応な場合の互換フォールバック
                result_data = solve_shiritori.solve_job(
                    input_path=input_path,
                    overrides_path=overrides_path,
                    max_rounds=req_dict["max_rounds"],
                    time_per_round=req_dict["time_per_round"],
                    workers=req_dict["workers"],
                    expand_choonpu=req_dict["expand_choonpu"],
                    devoice_dakuten=req_dict["devoice_dakuten"],
                    forbid_same_species=req_dict["forbid_same_species"],
                )
        else:
            # ソルバー未接続時の仮結果（入力行から start_pokemon に一致するものを先頭にする）
            rows = []
            with input_path.open("r", encoding="utf-8") as f:
                for idx, line in enumerate(f, start=1):
                    line = line.strip()
                    if not line:
                        continue
                    obj = json.loads(line)
                    name = obj.get("name") or obj.get("pokemon") or f"row_{idx}"
                    rows.append(
                        {
                            "order": idx,
                            "edge_id": idx,
                            "name": name,
                            "u": "?",
                            "v": "?",
                            "is_n_end": False,
                        }
                    )
            if start_pokemon:
                matched = [r for r in rows if r["name"] == start_pokemon]
                others = [r for r in rows if r["name"] != start_pokemon]
                rows = matched + others
                for i, r in enumerate(rows, start=1):
                    r["order"] = i
                    r["edge_id"] = i

            result_data = {
                "count": len(rows),
                "verified": False,
                "start_pokemon": start_pokemon,
                "errors": ["solve_shiritori.solve_job が未実装のため仮結果を返しています"],
                "rules": {
                    "expand_choonpu": req_dict["expand_choonpu"],
                    "devoice_dakuten": req_dict["devoice_dakuten"],
                    "forbid_same_species": req_dict["forbid_same_species"],
                },
                "trail": rows,
            }

        out_path = _result_path(job_id)
        out_path.write_text(json.dumps(result_data, ensure_ascii=False, indent=2), encoding="utf-8")

        job["status"] = "completed"
        job["finished_at"] = _now_iso()
        job["result_path"] = str(out_path)
    except Exception as exc:
        job["status"] = "failed"
        job["finished_at"] = _now_iso()
        job["error"] = str(exc)


@app.get("/")
def index() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="static/index.html が見つかりません")
    return FileResponse(index_path)


@app.post("/jobs")
def create_job(req: JobCreateRequest, background_tasks: BackgroundTasks) -> dict[str, Any]:
    job_id = uuid.uuid4().hex[:12]
    job = {
        "job_id": job_id,
        "status": "queued",
        "created_at": _now_iso(),
        "started_at": None,
        "finished_at": None,
        "error": None,
        "request": req.model_dump(),
    }
    JOBS[job_id] = job
    background_tasks.add_task(_run_solver_job, job_id, req.model_dump())
    return {"job_id": job_id, "status": job["status"], "created_at": job["created_at"]}


@app.get("/jobs")
def list_jobs(limit: int = Query(default=50, ge=1, le=200)) -> list[dict[str, Any]]:
    items = sorted(JOBS.values(), key=lambda x: x["created_at"], reverse=True)[:limit]
    return [
        {
            "job_id": j["job_id"],
            "status": j["status"],
            "created_at": j["created_at"],
            "started_at": j.get("started_at"),
            "finished_at": j.get("finished_at"),
            "error": j.get("error"),
        }
        for j in items
    ]


@app.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict[str, Any]:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="ジョブが見つかりません")
    return job


@app.get("/jobs/{job_id}/result")
def get_job_result(job_id: str) -> JSONResponse:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="ジョブが見つかりません")
    if job["status"] != "completed":
        raise HTTPException(status_code=409, detail=f"ジョブ未完了です (status={job['status']})")

    out_path = _result_path(job_id)
    if not out_path.exists():
        raise HTTPException(status_code=404, detail="結果JSONが見つかりません")

    data = json.loads(out_path.read_text(encoding="utf-8"))
    return JSONResponse(content=data)
