from solution import locate


def test_finds_middle():
    assert locate([1, 3, 5, 7, 9], 5) == 2


def test_finds_first():
    assert locate([1, 3, 5, 7, 9], 1) == 0


def test_missing_returns_negative_one():
    assert locate([1, 3, 5, 7, 9], 4) == -1
