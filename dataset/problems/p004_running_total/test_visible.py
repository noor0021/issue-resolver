from solution import running_total


def test_length_matches_input():
    assert len(running_total([4, 5, 6])) == 3


def test_differences_are_correct():
    result = running_total([4, 5, 6])
    assert result[1] - result[0] == 5
    assert result[2] - result[1] == 6


def test_empty_input():
    assert running_total([]) == []
