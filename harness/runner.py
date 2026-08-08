import argparse
import sys
import time

from agent.baseline import solve_once
from agent.llm import LLMClient
from agent.loop import ProblemOutcome, solve
from db import repository as repo
from db.session import SessionLocal, init_db
from dataset.loader import load_all


def _as_outcome(problem_id, single) -> ProblemOutcome:
    """Wrap a baseline Outcome in the loop's ProblemOutcome shape."""
    from agent.errors import AttemptRecord, ErrorKind

    record = AttemptRecord(
        number=1,
        kind=None if single.solved else ErrorKind.TEST_FAILURE,
        detail="" if single.solved else single.reason,
        completion_tokens=single.tokens,
    )
    return ProblemOutcome(problem_id, single.solved, [record])


def run(mode: str = "loop", max_attempts: int = 3,
        resume: int | None = None, pause_s: int = 20,
        on_event=None) -> int:
    init_db()
    session = SessionLocal()
    client = LLMClient()
    problems = load_all()

    repo.sync_problems(session, problems)

    if resume:
        run_row = repo.get_run(session, resume)
        if run_row is None:
            print(f"no run {resume}", file=sys.stderr)
            return 2
        done = repo.completed_problem_ids(session, resume)
        problems = [p for p in problems if p.id not in done]
        print(f"resuming run {resume}: {len(done)} done, {len(problems)} left")
    else:
        run_row = repo.create_run(session, client.config, mode, max_attempts)
        print(f"run {run_row.id} ({mode}, {client.config.model})")

    run_id = run_row.id
    if on_event:
        on_event("run_started", run_id=run_id, total=len(problems))

    try:
        for i, problem in enumerate(problems):
            print(f"[{i + 1}/{len(problems)}] {problem.id} ... ", end="", flush=True)
            if on_event:
                on_event("problem_started", problem_id=problem.id)
            started = time.monotonic()

            if mode == "baseline":
                outcome = _as_outcome(problem.id, solve_once(problem, client))
            else:
                outcome = solve(problem, client, max_attempts=max_attempts)

            elapsed = time.monotonic() - started
            repo.save_outcome(session, run_id, outcome, elapsed)

            if on_event:
                on_event("problem_done", problem_id=problem.id,
                         solved=outcome.solved, attempts=outcome.attempts_used)
            mark = "PASS" if outcome.solved else "FAIL"
            extra = "" if outcome.solved else f" ({outcome.final_kind})"
            print(f"{mark} in {outcome.attempts_used} attempt(s){extra}")

            if i < len(problems) - 1:
                time.sleep(pause_s)

    except KeyboardInterrupt:
        print("\ninterrupted — resume with --resume", run_id)
        repo.finish_run(session, run_id, error="interrupted")
        return 130
    except Exception as e:
        repo.finish_run(session, run_id, error=str(e)[:1000])
        raise

    repo.finish_run(session, run_id)

    session.expire_all()
    final = repo.get_run(session, run_id)
    print(f"\nrun {run_id}: {final.solved_count}/{len(final.results)} "
          f"({final.solve_rate:.0%})")
    print(client.usage_summary())
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["loop", "baseline"], default="loop")
    ap.add_argument("--max-attempts", type=int, default=3)
    ap.add_argument("--resume", type=int)
    ap.add_argument("--pause", type=int, default=20)
    args = ap.parse_args()
    return run(args.mode, args.max_attempts, args.resume, args.pause)


if __name__ == "__main__":
    sys.exit(main())
