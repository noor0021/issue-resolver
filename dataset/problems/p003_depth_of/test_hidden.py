from solution import depth_of


def test_right_only_child():
    tree = {"left": None, "right": {"left": None, "right": None}}
    assert depth_of(tree) == 2


def test_deep_right_chain():
    tree = {
        "left": None,
        "right": {"left": None, "right": {"left": None, "right": None}},
    }
    assert depth_of(tree) == 3


def test_empty():
    assert depth_of(None) == 0


def test_right_heavy_mixed():
    tree = {
        "left": None,
        "right": {
            "left": {"left": None, "right": None},
            "right": None,
        },
    }
    assert depth_of(tree) == 3