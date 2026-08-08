from agent.parser import extract_code


def test_plain_code():
    r = extract_code("def f():\n    return 1\n")
    assert r.ok and "def f" in r.code


def test_fenced_code():
    r = extract_code("Here's the fix:\n```python\ndef f():\n    return 1\n```\nDone!")
    assert r.ok
    assert "Here's the fix" not in r.code


def test_picks_longest_block():
    raw = "```python\nx = 1\n```\nbut actually:\n```python\ndef f():\n    return 2\n```"
    r = extract_code(raw)
    assert r.ok and "def f" in r.code


def test_unclosed_fence():
    r = extract_code("```python\ndef f():\n    return 1\n")
    assert r.ok


def test_empty():
    assert not extract_code("").ok


def test_prose_only():
    r = extract_code("The bug is an off-by-one on line 6.")
    assert not r.ok


def test_syntax_error():
    r = extract_code("```python\ndef broken(:\n```")
    assert not r.ok
    assert "syntax" in r.reason
