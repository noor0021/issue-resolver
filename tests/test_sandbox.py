from pathlib import Path

from agent.sandbox import run_tests

PROBLEM = Path("dataset/problems/p004_running_total")
BUGGY = (PROBLEM / "solution.py").read_text()
FIXED = BUGGY.replace("carried = 1", "carried = 0")


def test_buggy_passes_visible():
    result = run_tests(BUGGY, PROBLEM, "test_visible.py")
    assert result.passed
    assert result.total == 3


def test_buggy_fails_hidden():
    result = run_tests(BUGGY, PROBLEM, "test_hidden.py")
    assert not result.passed
    assert result.failed_count == 4
    assert result.failures[0].message


def test_fixed_passes_hidden():
    result = run_tests(FIXED, PROBLEM, "test_hidden.py")
    assert result.passed


def test_infinite_loop_times_out():
    code = "while True:\n    pass\n"
    result = run_tests(code, PROBLEM, "test_visible.py", timeout_s=3)
    assert result.timed_out


def test_syntax_error_is_crash_not_pass():
    result = run_tests("def broken(:\n", PROBLEM, "test_visible.py")
    assert not result.passed
