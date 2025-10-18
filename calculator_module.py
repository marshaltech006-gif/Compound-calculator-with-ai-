# calculator.py
from typing import Tuple

def compound_interest(principal: float, annual_rate_percent: float, years: float, n: int = 1, periodic_contribution: float = 0.0) -> Tuple[float, float]:
    """
    Calculate compound interest final amount with optional fixed periodic contribution.

    principal: initial principal (float)
    annual_rate_percent: annual nominal rate in percent, e.g., 5 for 5%
    years: total years (float)
    n: compounding periods per year (int)
    periodic_contribution: contribution per compounding period (float)

    Returns (final_amount, total_interest_earned)
    """
    # Validation and conversion
    if n <= 0:
        raise ValueError("n (compounding frequency) must be >= 1")
    if years < 0:
        raise ValueError("years must be >= 0")

    r = annual_rate_percent / 100.0  # convert to decimal
    # Basic compound formula for principal
    amount_principal = principal * (1 + r / n) ** (n * years)

    # If there is a periodic contribution (contribution per period),
    # we use future value of annuity formula at the same compounding frequency:
    # FV_contrib = contribution * [((1 + r/n)^(n*years) - 1) / (r/n)]
    fv_contrib = 0.0
    if periodic_contribution != 0:
        rate_per_period = r / n
        periods = n * years
        if rate_per_period == 0:
            fv_contrib = periodic_contribution * periods
        else:
            fv_contrib = periodic_contribution * (((1 + rate_per_period) ** periods - 1) / rate_per_period)

    final_amount = amount_principal + fv_contrib
    total_contributed = principal + periodic_contribution * (n * years)
    total_interest = final_amount - total_contributed
    # Round sensibly for currency display
    return round(final_amount, 2), round(total_interest, 2)
def simple_interest(principal: float, annual_rate_percent: float, years: float) -> Tuple[float, float]:
    """
    Calculate simple interest final amount.

    principal: initial principal (float)
    annual_rate_percent: annual nominal rate in percent, e.g., 5 for 5%
    years: total years (float)

    Returns (final_amount, total_interest_earned)
    """
    if years < 0:
        raise ValueError("years must be >= 0")

    r = annual_rate_percent / 100.0  # convert to decimal
    total_interest = principal * r * years
    final_amount = principal + total_interest
    # Round sensibly for currency display
    return round(final_amount, 2), round(total_interest, 2)