def best_index(items):
    """Return the position of the largest value in `items`, or -1 if empty."""
    if not items:
        return -1

    chosen = 0
    for i in range(1, len(items)):
        if items[i] >= items[chosen]:
            chosen = i

    return chosen