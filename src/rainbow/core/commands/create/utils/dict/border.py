"""
To convert the border data and metadata to a corresponding dictionary.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.core.utils import Border as Base

# API public
__all__ = ['Border']



class Border(Base):
    """
    To store the border information of a given cube.
    Also converts the data to a dictionary to use inside the HDF5 file.
    """

    __slots__ = ('_dict',)

    def __init__(self, xt_min: float, yt_min: float, zt_min: float) -> None:
        """
        Storing the border information of a given cube.
        The 'minima' property exists to make ndarray computations easier.
        Use the 'dictionary' property to access the dictionary representation.

        Arguments:
            xt_min -- float
                The minimum cartesian x-coordinate of the cube (in km).
            yt_min -- float
                The minimum cartesian y-coordinate of the cube (in km).
            zt_min -- float
                The minimum cartesian z-coordinate of the cube (in km).
        """

        # PARENT
        super().__init__(xt_min, yt_min, zt_min)

        # LAZY EVAL
        self._dict: dict[str, dict[str, str | float]] | None = None

    @property
    def dictionary(self) -> dict[str, dict[str, str | float]]:
        """
        Dictionary representation of the border information.

        Returns:
            dict[str, dict[str, str | float]]
                The dictionary representation of the border information.
        """

        if self._dict is None: self._dict = self._to_dict()
        return self._dict

    def _to_dict(self) -> dict[str, dict[str, str | float]]:
        """
        To convert the border information to a dictionary.

        Returns:
            dict[str, dict[str, str | float]]
                The dictionary representation of the border information.
        """

        info = {
            'xt_min': {
                'data': self.xt_min,
                'unit': 'km',
                'description': (
                    "The minimum X-axis Carrington Heliographic Coordinates value for each data "
                    "cube.\nThe X-axis in Carrington Heliographic Coordinates points towards the "
                    "First Point of Aries."
                ),
            }, 
            'yt_min': {
                'data': self.yt_min,
                'unit': 'km',
                'description': (
                    "The minimum Y-axis Carrington Heliographic Coordinates value for each data "
                    "cube.\nThe Y-axis in Carrington Heliographic Coordinates points towards the "
                    "ecliptic's eastern horizon."
                ),
            },
            'zt_min': {
                'data': self.zt_min,
                'unit': 'km',
                'description': (
                    "The minimum Z-axis Carrington Heliographic Coordinates value for each data "
                    "cube.\nThe Z-axis in Carrington Heliographic Coordinates points towards "
                    "Sun's north pole."
                ),
            },
        }
        return info
