"""Simple calculator module for testing."""


def add(a, b):
    """Add two numbers."""
    return a + b


def subtract(a, b):
    """Subtract b from a."""
    return a - b


def multiply(a, b):
    """Multiply two numbers."""
    return a * b


def divide(a, b):
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def power(a, b):
    """Raise a to the power of b."""
    return a ** b


def paginate(items, page, per_page):
    """
    Return a page of items.

    Bug: Off-by-one error for S2 scenario.
    """
    start = (page - 1) * per_page + 1  # BUG: Should be (page - 1) * per_page
    end = start + per_page
    return items[start:end]


def process_data(data):
    """
    Process data with complex nested logic.

    For S4 refactoring scenario.
    """
    results = []
    for item in data:
        if isinstance(item, dict):
            if 'value' in item:
                if item['value'] > 0:
                    if item['value'] < 100:
                        results.append(item['value'] * 2)
                    else:
                        results.append(item['value'])
                else:
                    results.append(0)
            else:
                results.append(None)
        else:
            results.append(None)
    return results
