"""
To fetch all the data from the .h5 file.
"""
from __future__ import annotations

# IMPORTs third-party
import h5py

# IMPORTs local
from rainbow.config import config
from .fit import Fit
from .data import Data, Cube, Satellite
from ..base import Border, Check, Voxel, UniqueVoxel

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING, Literal
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt

    # IMPORTs local
    from rainbow.typing import  ChoicesDict
    from ..base import Choice, Choices, Satellite as SatelliteChoice

# API public
__all__ = ['File']



class File:
    """
    To store all the information needed from the HDF5 file.
    """

    __slots__ = ('_file', '_choices', 'raw', 'clean', 'stereo', 'sdo', 'dx', 'dates', 'sdo_paths')

    def __init__(
            self,
            choices: ChoicesDict,
        ) -> None:
        """
        Stores all the information needed from the HDF5 file.

        Arguments:
            choices -- ChoicesDict
                The data choices to fetch.
        """

        self._choices = Check.choices(choices)

        # DATA
        self.raw: Data | None = None
        self.clean: Data | None = None
        self.stereo: Satellite | None = None
        self.sdo: Satellite | None = None

        # PLACEHOLDER
        self.dx: float
        self.dates: npt.NDArray[np.str_]
        self.sdo_paths: npt.NDArray[np.str_]

        # OPEN file
        self._file = h5py.File(name=config.file.data, mode='r')

        # RUN
        self._run()

    def _run(self) -> None:
        """
        Updates all the information needed from the HDF5 file.
        """

        # RAW
        if self._choices.raw:
            self.raw = self._populate(
                path='Filtered/All',
                choice=self._choices.raw,
            )

        # CLEAN
        if self._choices.clean:
            self.clean = self._populate(
                path='Filtered/Clean',
                choice=self._choices.clean,
            )

        # SATELLITEs
        if self._choices.sdo:
            self.sdo = self._get_satellite('sdo', self._choices.sdo)
        if self._choices.stereo:
            self.stereo = self._get_satellite('stereo', self._choices.stereo)

        # PLACEHOLDERs
        self.dx = self._file['dx'][...]
        self.dates = self._file['Dates'][...]
        self.sdo_paths = self._file['SDO paths'][...]

    def _get_satellite(self, sat: Literal['sdo', 'stereo'], choice: SatelliteChoice) -> Satellite:
        """
        Gets a given satellite data.

        Arguments:
            sat -- Literal['sdo', 'stereo']
                The chosen satellite.
            choice -- SatelliteChoice
                The satellite choices to fetch.

        Returns:
            Satellite
                The satellite data.
        """

        # LINE of SIGHT
        if choice.los:
            los: Voxel[np.uint16] = self._fetch_dataset(
                path=f'Filtered/{sat.upper()} line of sight'
            )  #type:ignore
        else:
            los = None

        # POSITIONs
        if choice.pos:
            pos = self._file[f'{sat.upper()} positions'][...]
        else:
            pos = None

        # FORMAT
        return Satellite(los=los, pos=pos)

    def _populate(self, path: str, choice: Choice) -> Data:
        """
        Fetches the information for a given dataset that can contain integration and fit data.

        Arguments:
            path -- str
                The path to the dataset.
            choice -- Choice
                The choices to fetch.

        Returns:
            Data
                The dataset data.
        """

        # INTEGRATIONs
        cubes: list[Cube[Voxel]] = []
        for integration in choice.integration:
            if not integration: continue
            sub_path = path + f'/{integration} hours'

            # COORDs
            if integration.voxel:
                voxel = self._fetch_dataset(sub_path)
            else:
                voxel = None

            # FITs
            fits = self._get_fit(sub_path, integration.fit)

            # SAVE
            cube: Cube[Voxel] = Cube(cube=voxel, fit=fits)  #type:ignore
            cubes.append(cube)

        # FULL
        if choice.full:
            sub_path = path + '/Full'
            if choice.full.voxel:
                voxel = self._fetch_dataset(sub_path, unique=True)
            else:
                voxel = None

            # FITs
            fits = self._get_fit(sub_path, choice.full.fit, unique=True)

            # SAVE
            full: Cube[UniqueVoxel] = Cube(cube=voxel, fit=fits)  #type:ignore
        else:
            full = None

        # SAVE
        return Data(cubes=cubes, full=full)

    def _get_fit(self, path: str, orders: list[int], unique: bool = False) -> list[Fit]:
        """
        Gets the fit data for a given dataset.

        Arguments:
            path -- str
                The path to the dataset.
            orders -- list[int]
                The polynomial fit orders.
            unique -- bool (default: False)
                Whether the data contains a unique cube (3D) or multiple cubes (4D).

        Returns:
            list[Fit]
                The fit data.
        """

        # FITs
        orders = sorted(orders)
        fits: list[Fit] = [None] * len(orders)  #type:ignore
        for n, order in enumerate(orders):
            sub_path = path + f'/{order} order'
            voxel = self._fetch_dataset(sub_path, unique=unique, values='params')

            # SAVE
            fits[n] = Fit(order=order, data=voxel)
        return fits

    def _fetch_dataset(
            self,
            path: str,
            unique: bool = False,
            values: Literal['coords', 'params'] = 'coords',
        ) -> Voxel | UniqueVoxel:
        """
        Fetches the dataset for a given path.

        Arguments:
            path -- str
                The path to the dataset.
            unique -- bool (default: False)
                Whether the data contains a unique cube (3D) or multiple cubes (4D).
            values -- Literal['coords', 'params'] (default: 'coords')
                Whether to fetch the coordinates or the fit parameters.

        Returns:
            Voxel | UniqueVoxel
                The dataset data.
        """

        # FETCH
        group = self._file[path]
        border = Border(
            xt_min=group['xt_min'][...],
            yt_min=group['yt_min'][...],
            zt_min=group['zt_min'][...],
        )
        coords = group[values]

        # FORMAT
        if not unique: return Voxel(data=coords, border=border)
        return UniqueVoxel(data=coords, border=border)

    def close(self) -> None:
        """
        Close the .h5 file.
        """
        self._file.close()
