from solution import compact


def test_touching_spans_merge():
    assert compact([(1, 3), (3, 5)]) == [(1, 5)]


def test_chain_of_touching():
    assert compact([(1, 2), (2, 3), (3, 4)]) == [(1, 4)]


def test_touching_after_reorder():
    assert compact([(5, 7), (1, 5)]) == [(1, 7)]


def test_nested_still_merges():
    assert compact([(1, 9), (3, 4)]) == [(1, 9)]


def test_mixed():
    assert compact([(1, 2), (2, 4), (7, 8)]) == [(1, 4), (7, 8)]
