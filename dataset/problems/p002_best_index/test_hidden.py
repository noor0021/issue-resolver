from solution import best_index


def test_duplicate_max_returns_first():
    assert best_index([2, 9, 4, 9]) == 1


def test_all_equal_returns_first():
    assert best_index([5, 5, 5]) == 0


def test_two_equal_maxima():
    assert best_index([6, 6]) == 0


def test_single_element():
    assert best_index([4]) == 0


def test_empty_list():
    assert best_index([]) == -1