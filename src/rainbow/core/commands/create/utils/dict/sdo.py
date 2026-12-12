"""
To convert the SDO data to a dictionary.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# IMPORTs local
from ..sdo import Sdo as Base

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt

# API public
__all__ = ['Sdo']



class Sdo(Base):
    """
    To get the SDO acquisitions data and metadata.
    Also converts the data to a dictionary to use inside the HDF5 file.
    """

    __slots__ = ('_dict',)

    def __init__(
            self,
            processes: int = 1,
            cadence_1min: bool = False,
        ) -> None:
        """
        Fetches the SDO acquisition data and metadata.
        Use the 'dictionary' property to access the dictionary representation.

        Args:
            processes -- int (default: 1)
                The number of processes to use for the multiprocessing.
            cadence_1min -- bool (default: False)
                Whether to keep only the protuberance dates or all the SDO acquisitions with a
                cadence of 1 minute.
        """

        # PARENT
        super().__init__(processes=processes, cadence_1min=cadence_1min)

        # EVAL lazy
        self._dict: dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]] | None = None

    @property
    def dictionary(
            self,
        ) -> dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]:
        """
        Dictionary containing the SDO acquisitions metadata.

        Returns:
            dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]
                The dictionary containing the SDO acquisition dates, file paths, and positions in
                Cartesian Heliocentric Coordinates.
        """

        if self._dict is None: self._dict = self._to_dict()
        return self._dict

    def _to_dict(self) -> dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]:
        """
        Converts the SDO data and metadata to a dictionary.

        Returns:
            dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]
                The dictionary containing the SDO acquisition dates, file paths, and positions in
                Cartesian Heliocentric Coordinates.
        """

        dates = {
            'data': np.array(
                object=[meta.date_obs.strftime("%Y-%m-%dT%H-%M-%S") for meta in self._sdo],  #type:ignore
                dtype='S19',
            ),
            'unit': 'none',
            'description': (
                "The dates of the SDO acquisitions for which a STEREO B 30.4nm acquisition exists."
            ),
        }
        paths = {  
            'data': np.array(
                object=[meta.ias_location for meta in self._sdo],
                dtype='S40',
            ),
            'unit': 'none',
            'description': (
                "The IAS server paths to the SDO FITS files corresponding to the dates given in "
                "the 'Dates' dataset."
            ),
        }
        positions = {
            'data': self.positions,
            'unit': 'km',
            'description': (
                "The position of the SDO satellite during the observations in cartesian "
                "heliocentric coordinates.\nThe shape of the data is (N, 3) where N represents "
                "the time indexes for the data and the 3 the x, y, z position of the satellite."
            ),
        }

        # FORMAT
        info = {
            'SDO dates': dates,
            'SDO paths': paths,
            'SDO positions': positions,
        }
        return info  #type:ignore
