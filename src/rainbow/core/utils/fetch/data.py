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
    from ..base import Border, Unique, Multiple
    from .fit import Fit, UniqueFit

# API public
__all__ = ['Data', 'UniqueData']



class Base[T: Fit | UniqueFit]:
    """
    To store voxels and corresponding fit parameters.
    """

    __slots__ = ('border', 'fit', '_data')

    def __init__(
            self,
            data: Dataset,
            border: Border,
            fit: list[T] | None = None,
        ) -> None:
        """
        Stores voxels and corresponding fit parameters.

        Arguments:
            data -- Dataset
                The coordinates of the voxels.
            border -- Border
                The border information of the voxels.
            fit -- list[T] | None (default: None)
                The fit parameters for the voxels. None if no fit parameters are available.
        """

        # PUBLIC
        self.border = border
        self.fit = fit

        # PRIVATE
        self._data = data


class Data(Multiple[np.uint16], Base[Fit]):
    """
    To store voxels of multiple cubes and the corresponding fit parameters.
    """

    __slots__ = ()

    def __init__(self, coords: Dataset, border: Border, fit: list[Fit] | None = None) -> None:
        """
        Stores voxels of multiple cubes and the corresponding fit parameters.

        Arguments:
            coords -- Dataset
                The coordinates of the voxels of all the different cubes. Has shape (4, n_voxels).
            border -- Border
                The border information of the voxels.
            fit -- list[Fit] | None (default: None)
                The fit parameters for the voxels. None if no fit parameters are available.
        """
        super().__init__(data=coords, border=border, fit=fit)


class UniqueData(Unique[np.uint16], Base[UniqueFit]):
    """
    To store voxels of a cube and the corresponding fit parameters.
    """

    __slots__ = ()

    def __init__(
            self,
            coords: Dataset,
            border: Border,
            fit: list[UniqueFit] | None = None,
        ) -> None:
        """
        Stores voxels of a cube and the corresponding fit parameters.

        Arguments:
            coords -- Dataset
                The coordinates of the voxels for the cube.
            border -- Border
                The border information of the voxels.
            fit -- list[UniqueFit] | None (default: None)
                The fit parameters for the voxels of the cube. None if no fit parameters are
                available.
        """
        super().__init__(data=coords, border=border, fit=fit)
