"""
To convert the feet information to a corresponding dictionary.
"""
from __future__ import annotations

# IMPORTs local
from ..fit import Feet as Base

# API public
__all__ = ['Feet']



class Feet(Base):
    """
    todo update docstring
    To convert the feet information to a corresponding dictionary.
    """

    __slots__ = ('_dict',)

    def __init__(
            self,
            sigma: float = 1e-4,
            south_sigma: float = 5.,
            threshold: float = 0.03,
        ) -> None:
        """
        todo update docstring by adding the other arguments
        To store the feet information to a corresponding dictionary.
        Use the 'dictionary' property to access the dictionary representation.

        Arguments:
            sigma -- float
                The sigma uncertainty in the feet used during the curve fitting of the data points.
            south_sigma -- float
                The sigma uncertainty in the south leg used during the curve fitting of the data
                points.
            threshold -- float
                The threshold used to filter the data in the feet curve fitting.
        """

        # PUBLIC
        self.sigma = sigma
        self.south_sigma = south_sigma
        self.threshold = threshold

        # EVAL lazy
        self._dict: dict[str, dict[str, str | float]] | None = None

    @property
    def dictionary(self) -> dict[str, dict[str, str | float]]:
        """
        Dictionary representation of the feet information.

        Returns:
            dict[str, dict[str, str | float]]
                The feet information.
        """

        if self._dict is None: self._dict = self._to_dict()
        return self._dict

    def _to_dict(self) -> dict[str, dict[str, str | float]]:
        """
        To convert the feet information to a corresponding dictionary.

        Returns:
            dict[str, dict[str, str | float]]
                The feet information.
        """

        # INFO
        feet_sigma = {
            'value': self.sigma,
            'unit': 'none',
            'description': (
                "The sigma uncertainty in the feet used during the curve fitting of the data "
                "points. The lower the value, the higher the weight given to the feet positions."
            ),
        }
        leg_threshold = {
            'value': self.threshold,
            'unit': 'none',
            'description': (
                "The threshold used to filter the data in the feet curve fitting. The lower the "
                "value, the less data is considered to be part of the 'left' leg. Information "
                "used with the leg sigma (as a the weight for the leg can be different than for "
                "the two unique voxel representing the feet)."
            ),
        }
        leg_sigma = {
            'value': self.south_sigma,
            'unit': 'none',
            'description': (
                "The sigma uncertainty in the south leg used during the curve fitting of the data "
                "points. The lower the value, the higher the weight given to the south leg."
            ),
        }

        # FORMAT
        information = {
            'Feet sigma': feet_sigma,
            'Left threshold': leg_threshold,
            'South sigma': leg_sigma,
        }
        return information
