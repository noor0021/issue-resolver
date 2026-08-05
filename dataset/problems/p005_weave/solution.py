def weave(left, right):
    """Combine two sorted lists into one sorted list."""
    i = 0
    j = 0
    output = []

    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            output.append(left[i])
            i += 1
        elif left[i] > right[j]:
            output.append(right[j])
            j += 1
        else:
            output.append(left[i])
            i += 1
            j += 1

    output.extend(left[i:])
    output.extend(right[j:])
    return output
