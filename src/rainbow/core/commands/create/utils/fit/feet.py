"""
To setup the feet position and weights for the curve fitting.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# IMPORTs local
from rainbow.core.utils import Data

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt

# API public
__all__ = ['Feet']



class Feet:
    #todo add docstring

    __slots__ = ('sigma', 'south_sigma', 'threshold', 'position', '_carrington')

    def __init__(
            self,
            position: tuple[tuple[float, float, float], tuple[float, float, float]] = (
                (-177, 14.5, 6.96e5),
                (-163.5, -16.5, 6.96e5),
            ),
            sigma: float = 1e-4,
            south_sigma: float = 5.,
            threshold: float = 0.03,
        ) -> None:
        #todo add docstring

        # PUBLIC
        self.position = position
        self.sigma = sigma
        self.south_sigma = south_sigma
        self.threshold = threshold

        # EVAL lazy
        self._carrington: npt.NDArray[np.float32] | None = None

    @property
    def carrington(self) -> npt.NDArray[np.float32]:
        #todo add docstring

        if self._carrington is None: self._carrington = self._to_carrington()
        return self._carrington

    def _to_carrington(self) -> npt.NDArray[np.float32]:
        #todo add docstring
        #todo check if the conversion is the right one given the input lon lat

        carrington = np.empty((2, 3), dtype=np.float32)
        for i, (lon, lat, r) in enumerate(self.position):
            lon = np.deg2rad(lon)
            lat = np.deg2rad(lat)

            x = r * np.cos(lat) * np.cos(lon)
            y = r * np.cos(lat) * np.sin(lon)
            z = r * np.sin(lat)
            carrington[i] = (x, y, z)
        return carrington

    def add_feet(self, data: Data) -> Data:
        #todo add docstring

        pass