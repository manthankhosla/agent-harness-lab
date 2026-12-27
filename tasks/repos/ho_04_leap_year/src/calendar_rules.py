"""Gregorian calendar validation."""


def is_leap_year(year: int) -> bool:
    """Return True if year is a Gregorian leap year."""
    if year < 1:
        raise ValueError("year must be >= 1")
    return (year % 4 == 0 or year % 100 != 0) and (year % 400 == 0)
