"""
To fetch all the data from the .h5 file.
"""
from __future__ import annotations

# IMPORTs third-party
import h5py

# IMPORTs local
from rainbow.config import config
from .data import Data, UniqueData
from ..base import Border, ChoicesType, Check

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt

    # IMPORTs local
    from rainbow.typing import FileMode
    from ..base import Choices

# API public
__all__ = ['All']



class All:
    # todo add docstring
    # todo add slots

    def __init__(
            self,
            choices: ChoicesType,
            mode = 'r',  #! Most likely not needed as this is fetch. Will see at the end.
        ) -> None:
        # todo add docstring

        self._choices = Check.choices(choices)

        # DATA
        self.raw: list[Data] = []
        self.clean: list[Data] = []
        self.los_sdo: Data | None = None
        self.los_stereo: Data | None = None
        self.pos: list[npt.NDArray[np.float32]] = []  #! JUST A PATCH FOR NOW

        # OPEN
        self._file = h5py.File(name=config.file.data, mode=mode)

    def _update(self) -> None:
        # todo add docstring

        # RAW
        if self._choices.raw.voxel:

        # LINE OF SIGHTs
        if self._choices.los_sdo:
            border, coords = self._fetch_dataset(
                'Filtered/SDO line of sight'
            )
            self.los_sdo = Data(coords, border)
        if self._choices.los_stereo:
            border, coords = self._fetch_dataset(
                'Filtered/SDO line of stereo'
            )
            self.los_stereo = Data(coords, border)

        # POSITIONs
        if self._choices.pos == 'sdo':
            path = 'SDO positions'
            coords = self._file[path][...]
            self.pos.append(coords)
        if self._choices.pos == 'stereo':
            path = 'STEREO B positions'
            coords = self._file[path][...]
            self.pos.append(coords)


    def _fetch_dataset(self, path_group: str) -> tuple[Border, h5py.Dataset]:
        # todo add docstring

        group = self._file[path_group]
        border = Border(
            xt_min=group['xt_min'][...],
            yt_min=group['yt_min'][...],
            zt_min=group['zt_min'][...],
        )
        coords = group['coords']
        return border, coords

    def close(self) -> None:
        """
        Close the .h5 file.
        """
        self._file.close()
