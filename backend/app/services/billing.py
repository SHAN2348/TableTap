def calculate_line_total(unit_price_paise: int, quantity: int) -> int:
    """Return the total for one line item, in paise."""
    if quantity <= 0:
        raise ValueError("Quantity must be at least 1.")
    if unit_price_paise < 0:
        raise ValueError("Price cannot be negative.")
    return unit_price_paise * quantity


def calculate_bill_total(line_totals: list[int]) -> int:
    """Return the bill total for a list of line totals, in paise."""
    return sum(line_totals)