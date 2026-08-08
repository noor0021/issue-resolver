import json
from dataclasses import dataclass
from pathlib import Path

PROBLEMS_DIR = Path(__file__).parent / "problems"


@dataclass
class Problem:
    id: str
    dir: Path
    issue: str
    source: str
    bug_category: str
    broken_function: str
    difficulty: str
    issue_precision: str


def load_problem(problem_dir: Path) -> Problem:
    problem_dir = Path(problem_dir)
    meta = json.loads((problem_dir / "meta.json").read_text())
    return Problem(
        id=meta["id"],
        dir=problem_dir,
        issue=meta["issue"],
        source=(problem_dir / "solution.py").read_text(),
        bug_category=meta.get("bug_category", "unknown"),
        broken_function=meta.get("broken_function", ""),
        difficulty=meta.get("difficulty", "unknown"),
        issue_precision=meta.get("issue_precision", "unknown"),
    )


def load_all() -> list[Problem]:
    dirs = sorted(d for d in PROBLEMS_DIR.iterdir() if d.is_dir())
    return [load_problem(d) for d in dirs]
