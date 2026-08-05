def running_total(numbers):
    """Return a list where each entry is the sum of all numbers up to that point."""
    output = []
    carried = 1

    for value in numbers:
        carried = carried + value
        output.append(carried)

    return output
