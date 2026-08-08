import sys
import time
from dataclasses import dataclass
from pathlib import Path

from agent.llm import LLMClient
from agent.parser import extract_code
from agent.sandbox import run_tests
from dataset.loader import Problem, load_all

PROMPT = (Path(__file__).parent / "prompts" / "fix_patch.txt").read_text()


@dataclass
class Outcome:
    problem_id: str
    solved: bool
    reason: str
    tokens: int


def solve_once(problem: Problem, client: LLMClient) -> Outcome:
    prompt = PROMPT.format(issue=problem.issue, source=problem.source)
    resp = client.complete(prompt)

    parsed = extract_code(resp.text)
    if not parsed.ok:
        return Outcome(problem.id, False, f"parse: {parsed.reason}", resp.total_tokens)

    result = run_tests(parsed.code, problem.dir, "test_hidden.py")
    reason = "solved" if result.passed else result.summary()
    return Outcome(problem.id, result.passed, reason, resp.total_tokens)


def main() -> int:
    client = LLMClient()
    problems = load_all()
    outcomes = []

    for i, problem in enumerate(problems):
        print(f"[{i + 1}/{len(problems)}] {problem.id} ... ", end="", flush=True)
        outcome = solve_once(problem, client)
        outcomes.append(outcome)
        print(f"{'PASS' if outcome.solved else 'FAIL'}  ({outcome.reason})")

        if i < len(problems) - 1:
            time.sleep(20)

    solved = sum(o.solved for o in outcomes)
    print(f"\nbaseline: {solved}/{len(outcomes)} solved")
    print(client.usage_summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())
