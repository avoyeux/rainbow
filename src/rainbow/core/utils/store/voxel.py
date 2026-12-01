"""
To store the information of voxel coordinates.
"""
from __future__ import annotations

# IMPORTs local
from ..base import Unique, Multiple

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt

    # IMPORTs local
    from ..base import Border

# API public
__all__ = ['UniqueVoxels', 'Voxels']



class Base:
    """
    To store the information of voxel coordinates.
    """

    __slots__ = ('_data', 'borders')

    def __init__(self, coords: npt.NDArray[np.uint16], border: Border):
        """
        Stores the information on voxel coordinates.

        Arguments:
            coords -- npt.NDArray[np.uint16]
                The index positions of the voxels, i.e. shape (3 or 4, n_voxels).
            border -- Border
                The border information of the cube.
        """

        self._data = coords
        self.borders = border


class UniqueVoxels(Unique[np.uint16], Base):
    """
    To store the information of a single cube of voxels.
    """

    __slots__ = ()

    def __init__(
            self,
            coords: npt.NDArray[np.uint16],  #? should I also let float32 ?
            border: Border,
        ) -> None:
        """
        Stores the information of a single cube of voxels.

        Arguments:
            coords -- npt.NDArray[np.uint16]
                The index positions of the voxels in the cube, i.e. shape (3, n_voxels).
            border -- Border
                The border information of the cube.
        """
        super().__init__(coords, border)


class Voxels(Multiple[np.uint16], Base):
    """
    To store the information of multiple cubes of voxels.
    """

    __slots__ = ()

    def __init__(
            self,
            coords: npt.NDArray[np.uint16],  #? should I also let float32 ?
            border: Border,
        ) -> None:
        """
        Stores the information of multiple cubes of voxels.

        Arguments:
            coords -- npt.NDArray[np.uint16]
                The index positions of the voxels in the cubes, i.e. shape (4, n_voxels).
            border -- Border
                The border information of the cubes.
        """
        super().__init__(coords, border)
