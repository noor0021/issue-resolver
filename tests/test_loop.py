from unittest.mock import patch

from agent.errors import ErrorKind
from agent.llm import LLMResponse
from agent.loop import solve
from dataset.loader import load_problem

PROBLEM = load_problem("dataset/problems/p004_running_total")
GOOD = "def running_total(numbers):\n    out = []\n    c = 0\n    for v in numbers:\n        c += v\n        out.append(c)\n    return out\n"
BAD = "def running_total(numbers):\n    return [1 for _ in numbers]\n"


def _resp(text):
    return LLMResponse(text=text, prompt_tokens=10, completion_tokens=10,
                       attempts=1, latency_s=0.1)


def test_recovers_on_second_attempt():
    with patch("agent.llm.LLMClient.complete", side_effect=[_resp(BAD), _resp(GOOD)]):
        from agent.llm import LLMClient
        outcome = solve(PROBLEM, LLMClient(), max_attempts=3)
    assert outcome.solved
    assert outcome.attempts_used == 2
    assert outcome.attempts[0].kind == ErrorKind.TEST_FAILURE


def test_stops_on_duplicate_patch():
    with patch("agent.llm.LLMClient.complete", side_effect=[_resp(BAD), _resp(BAD)]):
        from agent.llm import LLMClient
        outcome = solve(PROBLEM, LLMClient(), max_attempts=3)
    assert not outcome.solved
    assert outcome.attempts[-1].kind == ErrorKind.DUPLICATE_PATCH


def test_respects_max_attempts():
    bad2 = BAD.replace("1 for", "2 for")
    bad3 = BAD.replace("1 for", "3 for")
    with patch("agent.llm.LLMClient.complete",
               side_effect=[_resp(BAD), _resp(bad2), _resp(bad3)]):
        from agent.llm import LLMClient
        outcome = solve(PROBLEM, LLMClient(), max_attempts=3)
    assert not outcome.solved
    assert outcome.attempts_used == 3
