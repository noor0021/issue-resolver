from solution import weave


def test_interleaved():
    assert weave([1, 3, 5], [2, 4, 6]) == [1, 2, 3, 4, 5, 6]


def test_one_empty():
    assert weave([], [1, 2]) == [1, 2]


def test_disjoint_ranges():
    assert weave([1, 2], [8, 9]) == [1, 2, 8, 9]
