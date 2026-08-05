from solution import best_index


def test_largest_in_middle():
    assert best_index([3, 9, 4]) == 1


def test_largest_at_end():
    assert best_index([1, 2, 8]) == 2


def test_largest_at_start():
    assert best_index([7, 2, 5]) == 0