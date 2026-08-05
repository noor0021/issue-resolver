def depth_of(node):
    """
    Return the number of levels in a nested structure.

    A node is either None or a dict with 'left' and 'right' keys,
    each holding another node.
    """
    if node is None:
        return 0

    if node["left"] is None:
        return 1

    left = depth_of(node["left"])
    right = depth_of(node["right"])

    if left > right:
        return left + 1
    return right + 1