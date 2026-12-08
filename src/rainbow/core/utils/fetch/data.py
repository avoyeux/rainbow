"""
Main class to store voxels and corresponding fit parameters.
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
    from .fit import Fit

# API public
__all__ = ['Data', 'Cube']



class Cube[T: Voxel | UniqueVoxel]:
    """
    To store voxels and corresponding fit parameters.
    """

    __slots__ = ('integration', 'fit', '_data')

    def __init__(
            self,
            cube: T | None = None,
            integration: int = 0,
            fit: list[Fit[T]]| None = None,
        ) -> None:
        """
        Stores voxels and corresponding fit parameters.

        Arguments:
            cube -- T | None (default: None)
                The cube of voxels with border information. None if no cube data is chosen.
            integration -- int (default: 0)
                The integration time in hours. 0 for no integration.
            fit -- list[T] | None (default: None)
                The fit parameters for the voxels. None if no fit parameters are chosen.
        """

        # PUBLIC
        self.integration = integration
        self.fit = fit

        # PRIVATE
        self._data = cube

    def __getitem__(self, item: int) -> npt.NDArray[np.uint16]:
        """
        The voxel coordinates for a given cube index.

        Arguments:
            item -- int
                The index of the voxel in the cube.

        Raises:
            ValueError
                If the voxel data is None.

        Returns:
            npt.NDArray[np.uint16]
                The coordinates of the voxel. Has shape (3, n_voxels).
        """

        if self._data is None: raise ValueError('Voxel data is None. No getitem possible.')
        return self._data[item]


class Data:
    """
    To store all the data for a given set of integration times and fit orders.
    """

    __slots__ = ('_cubes', '_integrations', 'full')

    def __init__(
            self,
            cubes: list[Cube[Voxel]] = [],
            full: Cube[UniqueVoxel] | None = None,
        ) -> None:
        """
        Stores all the data for a given set of integration times and fit orders.

        Arguments:
            cubes -- list[Cube[Voxel]]
                The data for a given set of integration times and fit orders.
            full -- Cube[UniqueVoxel] | None (default: None)
                The full integration data. None if no full integration data is chosen.
        """

        # PUBLIC
        self.full = full

        # PRIVATE
        self._cubes = cubes
        self._integrations = [cube.integration for cube in cubes]

    def __getitem__(self, item: int) -> Cube[Voxel]:
        """
        Gives the data for a given integration time.

        Arguments:
            item -- int
                The index of the cube in the data.

        Returns:
            Cube[Voxel]
                The data for a given integration time.
        """
        return self._cubes[item]

    def get(self, integration: int = 0) -> Cube[Voxel]:
        """
        Gives the data for a given integration time.

        Arguments:
            integration -- int (default: 0)
                The integration time in hours. 0 for no integration.

        Returns:
            Cube[Voxel]
                The data for a given integration time.
        """
        return self._cubes[self._integrations.index(integration)]


class Satellite:
    """
    To store the satellite data.
    """

    __slots__ = ('los', 'pos')

    def __init__(
            self,
            los: Voxel[np.uint16] | None,
            pos: npt.NDArray[np.float32] | None,
        ) -> None:
        """
        Stores a given satellite data.

        Arguments:
            los -- Voxel[np.uint16] | None
                The line of sight data. None if no line of sight data is chosen.
            pos -- npt.NDArray[np.float32] | None (default: None)
                The satellite position in cartesian space. None if no position data is chosen.
        """

        self.los = los
        self.pos = pos
