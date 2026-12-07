"""
Mixin classes used to fetch data from the h5py datasets.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING, Protocol
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt
    from h5py import Dataset

    # IMPORTs local
    from .data import Voxel

    class _HasData[T: np.generic](Protocol):
        """
        Attributes required for the 'Unique' and 'Multiple' mixins.
        """
        _data: Voxel[T]

# API public
__all__ = ['Unique', 'Multiple']



class Unique[T: np.generic]:
    """
    To define the data fetching for a dataset with a single cube.
    """

    __slots__ = ()

    def __getitem__(self: _HasData[T], item: int) -> npt.NDArray[T]:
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
        return self._data[...]


class Multiple[T: np.generic]:
    """
    To define the data fetching for a dataset with multiple cubes.
    """

    __slots__ = ()

    def __getitem__(self: _HasData[T], item: int) -> npt.NDArray[T]:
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
        return self._data[1:, data_filter]
