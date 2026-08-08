def normalize(entry):
    """Return (start, end) with start <= end."""
    a, b = entry
    if a <= b:
        return (a, b)
    return (b, a)


def overlaps(first, second):
    """True if the two spans share at least one unit of time."""
    return first[0] < second[1] and second[0] < first[1]


def merge_pair(first, second):
    """Combine two overlapping spans into one."""
    return (min(first[0], second[0]), max(first[1], second[1]))


def compact(entries):
    """
    Merge every group of overlapping spans and return them
    in ascending order of start time.
    """
    if not entries:
        return []

    spans = [normalize(e) for e in entries]
    spans.sort()

    output = [spans[0]]
    for span in spans[1:]:
        if overlaps(output[-1], span):
            output[-1] = merge_pair(output[-1], span)
        else:
            output.append(span)

    return output
