from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from agent.errors import AttemptRecord
from agent.loop import ProblemOutcome
from db.models import Attempt, ErrorRecord, Problem, ProblemResult, Run
from dataset.loader import Problem as DatasetProblem


def sync_problems(session: Session, problems: list[DatasetProblem]) -> int:
    """Upsert dataset problems into the DB. Returns count written."""
    for p in problems:
        row = session.get(Problem, p.id)
        if row is None:
            row = Problem(id=p.id)
            session.add(row)
        row.issue = p.issue
        row.source = p.source
        row.bug_category = p.bug_category
        row.broken_function = p.broken_function
        row.difficulty = p.difficulty
        row.issue_precision = p.issue_precision
        row.tier = "hard" if p.difficulty == "hard" else "easy"
    session.commit()
    return len(problems)


def create_run(session: Session, config, mode: str, max_attempts: int) -> Run:
    run = Run(
        mode=mode,
        model=config.model,
        provider=config.provider,
        temperature=config.temperature,
        reasoning_effort=config.reasoning_effort,
        max_attempts=max_attempts,
        status="running",
    )
    session.add(run)
    session.commit()
    return run


def save_outcome(
    session: Session,
    run_id: int,
    outcome: ProblemOutcome,
    duration_s: float = 0.0,
) -> ProblemResult:
    result = ProblemResult(
        run_id=run_id,
        problem_id=outcome.problem_id,
        solved=outcome.solved,
        attempts_used=outcome.attempts_used,
        total_tokens=outcome.tokens,
        duration_s=duration_s,
    )
    session.add(result)
    session.flush()

    for record in outcome.attempts:
        attempt = Attempt(
            result_id=result.id,
            number=record.number,
            succeeded=record.succeeded,
            patch=record.patch,
            prompt_tokens=record.prompt_tokens,
            completion_tokens=record.completion_tokens,
            latency_s=record.latency_s,
            tests_passed=record.tests_passed,
            tests_total=record.tests_total,
        )
        session.add(attempt)
        session.flush()

        if record.kind is not None:
            session.add(
                ErrorRecord(
                    attempt_id=attempt.id,
                    kind=record.kind.value,
                    detail=record.detail,
                    failed_tests=",".join(record.failed_test_names),
                    raw_output=record.detail,
                )
            )

    session.commit()
    return result


def finish_run(session: Session, run_id: int, error: str | None = None):
    run = session.get(Run, run_id)
    run.finished_at = datetime.now(timezone.utc)
    run.status = "failed" if error else "complete"
    run.error = error
    session.commit()


def completed_problem_ids(session: Session, run_id: int) -> set[str]:
    rows = session.scalars(
        select(ProblemResult.problem_id).where(ProblemResult.run_id == run_id)
    )
    return set(rows)


def get_run(session: Session, run_id: int) -> Run | None:
    return session.scalars(
        select(Run)
        .where(Run.id == run_id)
        .options(selectinload(Run.results).selectinload(ProblemResult.attempts))
    ).first()


def list_runs(session: Session, limit: int = 50) -> list[Run]:
    return list(
        session.scalars(
            select(Run)
            .order_by(Run.id.desc())
            .limit(limit)
            .options(selectinload(Run.results))
        )
    )
