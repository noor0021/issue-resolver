from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api import jobs
from db import repository as repo
from db.session import SessionLocal

router = APIRouter(prefix="/api")


class StartRunRequest(BaseModel):
    mode: str = "loop"
    max_attempts: int = 3
    pause_s: int = 20


@router.post("/runs")
def start_run(body: StartRunRequest):
    if not jobs.start(body.mode, body.max_attempts, body.pause_s):
        raise HTTPException(409, "a run is already in progress")
    return {"status": "started"}


@router.get("/runs/status")
def run_status():
    s = jobs.get_state()
    return {
        "run_id": s.run_id, "status": s.status, "current": s.current,
        "completed": s.completed, "total": s.total,
        "error": s.error, "log": s.log,
    }


@router.get("/runs")
def list_runs():
    session = SessionLocal()
    try:
        return [
            {
                "id": r.id, "mode": r.mode, "model": r.model,
                "status": r.status,
                "started_at": r.started_at.isoformat() if r.started_at else None,
                "solved": r.solved_count, "total": len(r.results),
                "solve_rate": round(r.solve_rate, 3),
            }
            for r in repo.list_runs(session)
        ]
    finally:
        session.close()


@router.get("/runs/{run_id}")
def get_run(run_id: int):
    session = SessionLocal()
    try:
        run = repo.get_run(session, run_id)
        if run is None:
            raise HTTPException(404, "no such run")
        return {
            "id": run.id, "mode": run.mode, "model": run.model,
            "status": run.status, "max_attempts": run.max_attempts,
            "solved": run.solved_count, "total": len(run.results),
            "results": [
                {
                    "problem_id": r.problem_id, "solved": r.solved,
                    "attempts_used": r.attempts_used,
                    "total_tokens": r.total_tokens,
                    "duration_s": round(r.duration_s, 2),
                }
                for r in run.results
            ],
        }
    finally:
        session.close()


@router.get("/runs/{run_id}/problems/{problem_id}")
def get_attempts(run_id: int, problem_id: str):
    session = SessionLocal()
    try:
        run = repo.get_run(session, run_id)
        if run is None:
            raise HTTPException(404, "no such run")
        match = next((r for r in run.results if r.problem_id == problem_id), None)
        if match is None:
            raise HTTPException(404, "problem not in this run")
        return {
            "problem_id": problem_id,
            "solved": match.solved,
            "attempts": [
                {
                    "number": a.number, "succeeded": a.succeeded,
                    "patch": a.patch,
                    "tests_passed": a.tests_passed, "tests_total": a.tests_total,
                    "tokens": a.prompt_tokens + a.completion_tokens,
                    "latency_s": round(a.latency_s, 2),
                    "error": (
                        {"kind": a.error.kind, "detail": a.error.detail,
                         "failed_tests": a.error.failed_tests}
                        if a.error else None
                    ),
                }
                for a in match.attempts
            ],
        }
    finally:
        session.close()
