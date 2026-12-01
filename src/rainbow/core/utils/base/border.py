"""
The base data formatting classes used throughout the project.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt

# API public
__all__ = ['Border']



class Border:
    """
    Stores the border information for a cube.
    """

    __slots__ = ('xt_min', 'yt_min', 'zt_min', '_minima')

    def __init__(self, xt_min: float, yt_min: float, zt_min: float) -> None:
        """
        Storing the border information of a given cube.
        The 'minima' property exists to make ndarray computations easier.

        Arguments:
            xt_min -- float
                The minimum cartesian x-coordinate of the cube (in km).
            yt_min -- float
                The minimum cartesian y-coordinate of the cube (in km).
            zt_min -- float
                The minimum cartesian z-coordinate of the cube (in km).
        """

        # BORDERs
        self.xt_min = xt_min
        self.yt_min = yt_min
        self.zt_min = zt_min

        # UTILITY
        self._minima = np.array(
            object=[xt_min, yt_min, zt_min],
            dtype=np.float32,
        )[:, None]

    @property
    def minima(self) -> npt.NDArray[np.float32]:
        """
        Returns:
            npt.NDArray[np.float32]
                The minimum cartesian coordinates of the cube (in km). Has shape (3, 1).
        """
        return self._minima
