"""
The base data formatting classes used throughout the project.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING, Any
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt
    from h5py import Dataset

# API public
__all__ = ['Border']



class Border:
    """
    To store the border information for a cube.
    """

    __slots__ = ('xmin', 'ymin', 'zmin', '_minima')

    def __init__(self, xmin: float, ymin: float, zmin: float) -> None:
        """
        Storing the border information of a given cube.
        The 'minima' property exists to make ndarray computations easier.

        Arguments:
            xmin -- float
                The minimum cartesian x-coordinate of the cube (in km).
            ymin -- float
                The minimum cartesian y-coordinate of the cube (in km).
            zmin -- float
                The minimum cartesian z-coordinate of the cube (in km).
        """

        # PUBLIC
        self.xmin = xmin
        self.ymin = ymin
        self.zmin = zmin

        # PRIVATE
        self._minima: npt.NDArray[np.float32] | None = None

    @property
    def minima(self) -> npt.NDArray[np.float32]:
        """
        Lazy evaluation of the minimum cartesian coordinates of the cube (in km).

        Returns:
            npt.NDArray[np.float32]
                The minimum cartesian coordinates of the cube (in km). Has shape (3, 1).
        """

        # EVAL lazy
        if self._minima is None:  #? change as might be called too many times
            self._minima = np.array(
                object=[self.xmin, self.ymin, self.zmin],
                dtype=np.float32,
            )[:, None]
        return self._minima
