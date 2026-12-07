"""
The main classes for pointing to the data.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt
    from h5py import Dataset

    # IMPORTs local
    from ..base import Voxel, UniqueVoxel
    from .fit import Fit

# API public
__all__ = ['Data', 'UniqueData']



class Data[T: Voxel | UniqueVoxel]:
    """
    To store voxels and corresponding fit parameters.
    """

    __slots__ = ('integration', 'fit', '_data')

    def __init__(
            self,
            cube: T,
            integration: int,
            fit: list[Fit[T]]| None,
        ) -> None:
        """
        todo update docstring
        Stores voxels and corresponding fit parameters.

        Arguments:
            data -- Dataset
                The coordinates of the voxels.
            border -- Border
                The border information of the voxels.
            integration -- int
                The integration time in hours. -1 for full integration. 0 for no integration.
            fit -- list[T] | None
                The fit parameters for the voxels. None if no fit parameters are available.
        """

        # PUBLIC
        self.integration = integration
        self.fit = fit

        # PRIVATE
        self._data = cube

    def __getitem__(self, item: int) -> npt.NDArray[np.uint16]:
        # todo add docstring
        return self._data[item]


a = Data[Voxel]()  # type: ignore
test = a[0]
b = a.fit[0] if a.fit is not None else None
val = b[0] if b is not None else None