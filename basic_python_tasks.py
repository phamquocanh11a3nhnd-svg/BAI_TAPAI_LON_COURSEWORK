"""Ví dụ Python cơ bản cho tính giai thừa, trung bình và lợi nhuận sau 12 tháng."""

import math
from statistics import mean


def factorial(n):
    """Trả về giai thừa của n (n!)."""
    if not isinstance(n, int):
        raise TypeError("Argument must be an integer.")
    if n < 0:
        raise ValueError("Factorial is not defined for negative integers.")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def average(numbers):
    """Tính giá trị trung bình của một dãy số."""
    if not numbers:
        raise ValueError("Input sequence cannot be empty.")
    return mean(numbers)


def future_value(principal, annual_rate, months=12, compounding_periods=12):
    """Tính giá trị tương lai sau `months` tháng với lãi suất hàng năm `annual_rate`.

    Giả sử lãi suất được tính theo công thức lãi kép theo kỳ.
    """
    if principal < 0:
        raise ValueError("Principal must be non-negative.")
    if months < 0:
        raise ValueError("Months must be non-negative.")
    if compounding_periods <= 0:
        raise ValueError("Compounding periods must be positive.")

    rate_per_period = annual_rate / compounding_periods
    total_periods = months * compounding_periods // 12
    return principal * (1 + rate_per_period) ** total_periods


if __name__ == "__main__":
    print("Ví dụ Python cơ bản")
    print("- Giai thừa 5:", factorial(5))
    print("- Giá trị trung bình của [1, 2, 3, 4, 5]:", average([1, 2, 3, 4, 5]))
    print("- Giá trị tương lai của 1000 VND sau 12 tháng với lãi suất 8%:", future_value(1000, 0.08))
