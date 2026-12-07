"""
To store dataclasses related to the saving and formatting of the volumetric protuberance
information.
"""
from __future__ import annotations

# IMPORTs local
from ..base import Voxel, UniqueVoxel

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt

# API public
__all__ = ['Fit']



class Fit[T: Voxel | UniqueVoxel]:
    """
    To store the polynomial fit parameters and corresponding border information.
    """

    __slots__ = ('order', '_data')

    def __init__(self, order: int, data: T) -> None:
        """
        todo update docstring
        Stores the polynomial fit parameters and corresponding border information.

        Arguments:
            order -- int
                The polynomial fit order.
            border -- Border
                The border information of the cube.
            data -- Dataset
                The polynomial fit parameters with shape (4, n_parameters).
        """

        # PUBLIC
        self.order = order

        # PRIVATE
        self._data = data

    def __getitem__(self, item: int) -> npt.NDArray[np.float64]:
        # todo add docstring
        return self._data[item]
