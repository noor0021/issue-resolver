def locate(values, wanted):
    """Return the index of `wanted` in the sorted list `values`, or -1."""
    low = 0
    high = len(values) - 1

    while low < high:
        mid = (low + high) // 2
        if values[mid] == wanted:
            return mid
        if values[mid] < wanted:
            low = mid + 1
        else:
            high = mid - 1

    return -1
