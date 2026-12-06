import pytest

from app.services.billing import calculate_bill_total, calculate_line_total


def test_line_total_multiplies_price_by_quantity():
    assert calculate_line_total(6000, 2) == 12000


def test_bill_total_sums_all_lines():
    # Masala Dosa x2 + Chicken Biryani x1 = 12000 + 18000
    assert calculate_bill_total([12000, 18000]) == 30000


def test_empty_bill_is_zero():
    assert calculate_bill_total([]) == 0


def test_zero_quantity_is_rejected():
    with pytest.raises(ValueError):
        calculate_line_total(6000, 0)


def test_negative_price_is_rejected():
    with pytest.raises(ValueError):
        calculate_line_total(-100, 1)