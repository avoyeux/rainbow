"""
To store dataclasses related to the saving and formatting of the volumetric protuberance
information.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt

    # IMPORTs local
    from ..base import Voxel, UniqueVoxel

# API public
__all__ = ['Fit']



class Fit[T: Voxel | UniqueVoxel]:
    """
    To store the polynomial fit parameters and corresponding border information.
    """

    __slots__ = ('order', '_data')

    def __init__(self, order: int, data: T) -> None:
        """
        Stores the polynomial fit parameters and corresponding border information.

        Arguments:
            order -- int
                The polynomial fit order.
            data -- T
                The polynomial fit parameters and corresponding border information.
        """

        # PUBLIC
        self.order = order

        # PRIVATE
        self._data = data

    def __getitem__(self, item: int) -> npt.NDArray[np.float64]:
        """
        The polynomial fit parameters for a given voxel index.

        Arguments:
            item -- int
                The index of the voxel in the cube.

        Returns:
            npt.NDArray[np.float64]
                The polynomial fit parameters of the voxel. Has shape (4, n_parameters).
        """
        return self._data[item]
