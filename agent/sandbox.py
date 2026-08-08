import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class TestFailure:
    name: str
    message: str


@dataclass
class TestResult:
    passed: bool
    total: int
    passed_count: int
    failed_count: int
    failures: list[TestFailure] = field(default_factory=list)
    duration_s: float = 0.0
    timed_out: bool = False
    crashed: bool = False
    stderr: str = ""

    def summary(self) -> str:
        if self.timed_out:
            return "TIMEOUT"
        if self.crashed:
            return f"CRASH: {self.stderr[:200]}"
        return f"{self.passed_count}/{self.total} passed"


def run_tests(
    source_code: str,
    problem_dir: Path,
    test_file: str = "test_visible.py",
    timeout_s: int = 10,
) -> TestResult:
    """
    Run `test_file` against `source_code` in an isolated temp directory.

    Only the requested test file is copied in, so a run against the
    visible tests cannot see or touch the hidden ones.
    """
    problem_dir = Path(problem_dir)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)

        (work / "solution.py").write_text(source_code)
        shutil.copy(problem_dir / test_file, work / test_file)
        (work / "pytest.ini").write_text(
            "[pytest]\naddopts = -p no:cacheprovider\n"
        )

        report_path = work / "report.json"

        try:
            proc = subprocess.run(
                [
                    sys.executable, "-m", "pytest", test_file,
                    "-q",
                    "--json-report",
                    f"--json-report-file={report_path}",
                ],
                cwd=work,
                capture_output=True,
                text=True,
                timeout=timeout_s,
            )
        except subprocess.TimeoutExpired:
            return TestResult(
                passed=False, total=0, passed_count=0, failed_count=0,
                timed_out=True, duration_s=float(timeout_s),
            )

        if not report_path.exists():
            return TestResult(
                passed=False, total=0, passed_count=0, failed_count=0,
                crashed=True,
                stderr=(proc.stderr or proc.stdout)[-2000:],
            )

        report = json.loads(report_path.read_text())

    summary = report.get("summary", {})
    total = summary.get("total", 0)
    passed_count = summary.get("passed", 0)
    failed_count = summary.get("failed", 0) + summary.get("error", 0)

    failures = []
    for test in report.get("tests", []):
        if test.get("outcome") == "passed":
            continue
        stage = test.get("call") or test.get("setup") or {}
        message = (stage.get("longrepr") or "").strip()
        failures.append(
            TestFailure(
                name=test.get("nodeid", "?").split("::")[-1],
                message=message[-800:],
            )
        )

    return TestResult(
        passed=(total > 0 and failed_count == 0),
        total=total,
        passed_count=passed_count,
        failed_count=failed_count,
        failures=failures,
        duration_s=report.get("duration", 0.0),
    )
