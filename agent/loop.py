import hashlib
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from openai import APIError

from agent.errors import AttemptRecord, ErrorKind, classify
from agent.llm import LLMClient
from agent.parser import extract_code
from agent.sandbox import TestResult, run_tests
from dataset.loader import Problem, load_all

PROMPTS = Path(__file__).parent / "prompts"
FIRST_PROMPT = (PROMPTS / "fix_patch.txt").read_text()
RETRY_PROMPT = (PROMPTS / "retry_patch.txt").read_text()

MAX_FAILURE_CHARS = 1500


@dataclass
class ProblemOutcome:
    problem_id: str
    solved: bool
    attempts: list[AttemptRecord] = field(default_factory=list)

    @property
    def attempts_used(self) -> int:
        return len(self.attempts)

    @property
    def tokens(self) -> int:
        return sum(a.tokens for a in self.attempts)

    @property
    def final_kind(self) -> ErrorKind | None:
        return self.attempts[-1].kind if self.attempts else None


def _digest(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()[:16]


def _format_failures(result: TestResult) -> str:
    if result.timed_out:
        return "The tests did not finish. Your code very likely loops forever."
    if result.crashed:
        return f"The file could not be imported:\n{result.stderr[:MAX_FAILURE_CHARS]}"

    chunks = []
    for failure in result.failures[:4]:
        chunks.append(f"--- {failure.name} ---\n{failure.message}")
    text = "\n\n".join(chunks)
    return text[:MAX_FAILURE_CHARS]


def solve(problem: Problem, client: LLMClient, max_attempts: int = 3) -> ProblemOutcome:
    outcome = ProblemOutcome(problem.id, solved=False)
    seen: set[str] = set()
    previous_code = ""
    previous_failures = ""

    for n in range(1, max_attempts + 1):
        if n == 1:
            prompt = FIRST_PROMPT.format(issue=problem.issue, source=problem.source)
        else:
            prompt = RETRY_PROMPT.format(
                issue=problem.issue,
                previous=previous_code,
                failures=previous_failures,
            )

        try:
            resp = client.complete(prompt)
        except APIError as e:
            outcome.attempts.append(
                AttemptRecord(number=n, kind=ErrorKind.API_ERROR, detail=str(e)[:500])
            )
            break

        record = AttemptRecord(
            number=n,
            kind=None,
            prompt_tokens=resp.prompt_tokens,
            completion_tokens=resp.completion_tokens,
            latency_s=resp.latency_s,
        )

        parsed = extract_code(resp.text)
        if not parsed.ok:
            record.kind, record.detail = classify(False, parsed.reason, None)
            outcome.attempts.append(record)
            previous_code = previous_code or problem.source
            previous_failures = f"Your output could not be parsed: {parsed.reason}"
            continue

        record.patch = parsed.code

        fingerprint = _digest(parsed.code)
        if fingerprint in seen:
            record.kind = ErrorKind.DUPLICATE_PATCH
            record.detail = "identical to an earlier attempt"
            outcome.attempts.append(record)
            break
        seen.add(fingerprint)

        result = run_tests(parsed.code, problem.dir, "test_hidden.py")
        record.tests_passed = result.passed_count
        record.tests_total = result.total
        record.failed_test_names = [f.name for f in result.failures]
        record.kind, record.detail = classify(True, "", result)

        outcome.attempts.append(record)

        if record.succeeded:
            outcome.solved = True
            break

        previous_code = parsed.code
        previous_failures = _format_failures(result)

    return outcome


def main() -> int:
    client = LLMClient()
    problems = load_all()
    outcomes = []

    for i, problem in enumerate(problems):
        print(f"[{i + 1}/{len(problems)}] {problem.id} ... ", end="", flush=True)
        outcome = solve(problem, client)
        outcomes.append(outcome)

        mark = "PASS" if outcome.solved else "FAIL"
        detail = "" if outcome.solved else f" ({outcome.final_kind})"
        print(f"{mark} in {outcome.attempts_used} attempt(s){detail}")

        if i < len(problems) - 1:
            time.sleep(20)

    solved = sum(o.solved for o in outcomes)
    total_attempts = sum(o.attempts_used for o in outcomes)
    print(f"\nloop: {solved}/{len(outcomes)} solved")
    print(f"attempts: {total_attempts} across {len(outcomes)} problems")
    print(client.usage_summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())
