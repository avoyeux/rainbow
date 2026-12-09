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
    To store the border information for a cube.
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
        if self._minima is None:
            self._minima = np.array(
                object=[self.xt_min, self.yt_min, self.zt_min],
                dtype=np.float32,
            )[:, None]
        return self._minima


class Voxel[T: np.generic]:
    """
    To store a dataset information with the values and corresponding border information.
    The values have a time dimension (represents 4D space).
    """

    __slots__ = ('_data', 'border')

    def __init__(self, data: Dataset | npt.NDArray[T], border: Border) -> None:
        """
        Storing the dataset information.
        Contains the values and the corresponding border information.
        The values have a time dimension (represents 4D space).

        Arguments:
            data -- Dataset | npt.NDArray[T]
                The values with shape (4, n_voxels).
            border -- Border
                The border information of the voxels.
        """

        self._data = data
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

        data_filter = self._data[0, :] == item
        return self._data[data_filter]


class UniqueVoxel[T: np.generic]:
    """
    To store a dataset information with the values and corresponding border information.
    The values have no time dimension (represents 3D space).
    """

    __slots__ = ('_data', 'border')

    def __init__(self, data: Dataset | npt.NDArray[T], border: Border) -> None:
        """
        Storing the dataset information.
        Contains the values and the corresponding border information.
        The values have no time dimension (represents 3D space).

        Arguments:
            data -- Dataset | npt.NDArray[T]
                The values with shape (3, n_values).
            border -- Border
                The border information of the voxels.
        """

        self._data = data
        self.border = border

    def __getitem__(self, item: Any) -> npt.NDArray[T]:
        """
        The data values for a dataset containing a unique cube.
        The 'item' argument is just a placeholder.

        Arguments:
            item -- Any
                Placeholder.

        Returns:
            npt.NDArray[T]
                The data values of the cube.
        """
        return self._data[...]
