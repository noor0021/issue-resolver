from dataclasses import dataclass, field
from enum import Enum


class ErrorKind(str, Enum):
    PARSE_FAILURE = "parse_failure"
    SYNTAX_ERROR = "syntax_error"
    TIMEOUT = "timeout"
    CRASH = "crash"
    TEST_FAILURE = "test_failure"
    DUPLICATE_PATCH = "duplicate_patch"
    API_ERROR = "api_error"
    NO_TESTS_COLLECTED = "no_tests_collected"


@dataclass
class AttemptRecord:
    number: int
    kind: ErrorKind | None
    detail: str = ""
    patch: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_s: float = 0.0
    tests_passed: int = 0
    tests_total: int = 0
    failed_test_names: list[str] = field(default_factory=list)

    @property
    def succeeded(self) -> bool:
        return self.kind is None

    @property
    def tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


def classify(parse_ok: bool, parse_reason: str, result) -> tuple[ErrorKind | None, str]:
    """Map a sandbox outcome onto an error taxonomy."""
    if not parse_ok:
        kind = (
            ErrorKind.SYNTAX_ERROR
            if "syntax" in parse_reason.lower()
            else ErrorKind.PARSE_FAILURE
        )
        return kind, parse_reason

    if result.timed_out:
        return ErrorKind.TIMEOUT, "execution exceeded time limit"
    if result.crashed:
        return ErrorKind.CRASH, result.stderr[:500]
    if result.total == 0:
        return ErrorKind.NO_TESTS_COLLECTED, "pytest collected nothing"
    if result.passed:
        return None, ""

    names = ", ".join(f.name for f in result.failures[:5])
    return ErrorKind.TEST_FAILURE, f"failing: {names}"
