from solution import locate


def test_finds_last():
    assert locate([1, 3, 5, 7, 9], 9) == 4


def test_single_element_present():
    assert locate([42], 42) == 0


def test_single_element_absent():
    assert locate([42], 7) == -1


def test_empty_list():
    assert locate([], 1) == -1


def test_two_elements():
    assert locate([1, 2], 2) == 1
