"""
To get the indices of the dates that are within the integration time.
"""
from __future__ import annotations

# IMPORTs standard
from datetime import datetime

# API public
__all__ = ['Date']



class Date:
    """
    To get the indices of the dates that are within the integration time.
    """

    __slots__ = ('dates',)

    def __init__(self, dates: list[datetime]) -> None:
        """
        Initializes the dates to be used in the 'integration' method.
        Instance is used to find the indices corresponding to the integration time.

        Arguments:
            dates -- list[datetime]
                The dates to be used in the 'integration' method.
                Must be sorted in ascending order.
        """
        self.dates = dates

    def integration(self, date: datetime, hours: int) -> list[int]:
        """
        Gives the indices of the dates that are within the integration time.

        Args:
            date -- datetime
                The date to compare with.
            hours -- int
                The integration time in hours.

        Returns:
            list[int]
                The indices of the dates that are within the integration time.
        """

        # SECONDs differences
        diff = [
            abs(round((date - value).total_seconds()))
            for value in self.dates
        ]

        # INTEGRATION indices
        interval = hours * 3600
        indices = [i for i, value in enumerate(diff) if value <= interval]
        return indices
