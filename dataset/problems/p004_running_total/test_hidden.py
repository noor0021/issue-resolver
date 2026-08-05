from solution import running_total


def test_simple_sequence():
    assert running_total([4, 5, 6]) == [4, 9, 15]


def test_single_value():
    assert running_total([7]) == [7]


def test_with_zeros():
    assert running_total([0, 0]) == [0, 0]


def test_negatives():
    assert running_total([-2, 3]) == [-2, 1]
