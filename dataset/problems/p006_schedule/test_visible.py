from solution import compact


def test_no_overlap():
    assert compact([(1, 2), (5, 6)]) == [(1, 2), (5, 6)]


def test_simple_overlap():
    assert compact([(1, 4), (2, 6)]) == [(1, 6)]


def test_reversed_input():
    assert compact([(6, 2), (1, 4)]) == [(1, 6)]


def test_empty():
    assert compact([]) == []
