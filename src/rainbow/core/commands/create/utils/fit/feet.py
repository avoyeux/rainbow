"""
To setup the feet position and weights for the curve fitting.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# IMPORTs local
from rainbow.core.utils import Data, Border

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

    def augment(self, data: Data) -> Data:
        #todo add docstring

        # FEET in carrington
        times: npt.NDArray[np.uint16] = np.unique(data._data[0, ...])
        feet = np.empty(
            shape=(4, len(times), len(self.position)),
            dtype=np.float32,
        )
        feet[0, ...] = times[:, None]
        feet[1:, ...] = self.carrington.T[:, None, :]
        feet = feet.reshape(4, -1)

        # CARRINGTON with feet
        new = np.empty(
            shape=(4, data._data.shape[1] + feet.shape[1]),
            dtype=np.float32,
        )
        new[..., :data._data.shape[1]] = data.carrington
        new[..., data._data.shape[1]:] = feet

        # INDICEs
        minima = new[1:, ...].min(axis=1)
        indices = np.empty(new.shape, dtype=np.uint16)
        indices[0, ...] = new[0, ...].astype(np.uint16)
        indices[1:, ...] = np.abs(new[1:, ...] - minima) // data.dx

        # CLEAN (might not be needed but still should even if its a long process)
        indices = np.unique(indices, axis=1)

        # FORMAT
        new_border = Border(
            xmin=float(minima[0]),
            ymin=float(minima[1]),
            zmin=float(minima[2]),
        )
        new_data = Data(
            data=indices,
            border=new_border,
            date=data._date,
            dx=data.dx,
        )
        return new_data
