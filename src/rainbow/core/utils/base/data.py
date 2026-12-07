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
__all__ = ['Border', 'Voxel', 'UniqueVoxel']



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



class Voxel[T: np.generic]:
    # todo add docstring

    __slots__ = ('_coords', 'border')

    def __init__(self, coords: Dataset | npt.NDArray[T], border: Border) -> None:  #? add annotation to numpy array ?
        # todo add docstring
        self._coords = coords
        self.border = border

    def __getitem__(self, item: int) -> npt.NDArray[T]:
        """
        The data values for a dataset containing multiple cubes.

        Arguments:
            item -- int
                The cube index for which to fetch the data values.

        Returns:
            npt.NDArray[T]
                The data values of the specified cube.
        """

        data_filter = self._coords[0, :] == item
        return self._coords[data_filter]


class UniqueVoxel[T: np.generic]:
    # todo add docstring

    __slots__ = ('_coords', 'border')

    def __init__(self, coords: Dataset | npt.NDArray[T], border: Border) -> None:  #? add annotation to numpy array ?
        # todo add docstring
        self._coords = coords
        self.border = border

    def __getitem__(self, item: Any) -> npt.NDArray[T]:
        """
        The data values for a dataset containing a unique cube.
        The 'item' argument is just a placeholder.

        Arguments:
            item -- int
                Placeholder.

        Returns:
            npt.NDArray[T]
                The data values of the cube.
        """
        return self._coords[...]
