"""Common utilities."""

from enum import Enum
from typing import Sequence


def human_readable(num: float) -> str:
    """Return a 'KaW' representation of a large number.

    I.e. 400T, 5Q, 3.3Qi.
    """
    magnitude = 0
    while abs(num) >= 1000:  # noqa: PLR2004
        magnitude += 1
        num /= 1000.0

    return "{:.2f}{}".format(num, ["", "K", "M", "B", "T", "Q", "Qi"][magnitude])


def combine_flags(flags: Sequence[Enum]) -> int:
    """Combines flags into a single integer.

    Args:
        flags (Sequence[Enum]): Enum flags to combine.

    Returns:
        int
    """
    flag = 0
    for f in flags:
        flag ^= f.value
    return flag
