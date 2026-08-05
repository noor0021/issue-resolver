from solution import weave


def test_shared_value_kept_twice():
    assert weave([1, 4], [4, 5]) == [1, 4, 4, 5]


def test_all_identical():
    assert weave([2, 2], [2, 2]) == [2, 2, 2, 2]


def test_repeated_overlap():
    assert weave([1, 3, 3], [3, 7]) == [1, 3, 3, 3, 7]


def test_both_empty():
    assert weave([], []) == []
