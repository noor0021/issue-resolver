from solution import depth_of


def test_single_node():
    assert depth_of({"left": None, "right": None}) == 1


def test_left_chain():
    tree = {"left": {"left": None, "right": None}, "right": None}
    assert depth_of(tree) == 2


def test_balanced():
    tree = {
        "left": {"left": None, "right": None},
        "right": {"left": None, "right": None},
    }
    assert depth_of(tree) == 2