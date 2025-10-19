"""Tests for calculator module."""
import pytest
from calculator import add, subtract, multiply, divide, power


class TestBasicOperations:
    """Test basic arithmetic operations."""

    def test_add_positive(self):
        assert add(2, 3) == 5

    def test_add_negative(self):
        assert add(-2, -3) == -5

    def test_add_mixed(self):
        assert add(2, -3) == -1

    def test_subtract_positive(self):
        assert subtract(5, 3) == 2

    def test_subtract_negative(self):
        assert subtract(-5, -3) == -2

    def test_multiply_positive(self):
        assert multiply(3, 4) == 12

    def test_multiply_by_zero(self):
        assert multiply(5, 0) == 0

    def test_divide_positive(self):
        assert divide(10, 2) == 5

    def test_divide_by_zero_raises(self):
        with pytest.raises(ValueError, match="Cannot divide by zero"):
            divide(10, 0)

    def test_power_positive(self):
        assert power(2, 3) == 8

    def test_power_zero(self):
        assert power(5, 0) == 1

    def test_power_negative(self):
        assert power(2, -1) == 0.5
