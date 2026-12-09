"""
To convert the STEREO data to a dictionary.
"""
from __future__ import annotations

# IMPORTs standard
from datetime import datetime

# IMPORTs local
from ..stereo import Stereo as Base

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt

# API public
__all__ = ['Stereo']



class Stereo(Base):
    """
    To get and fit the STEREO positions.
    Also converts the data to a dictionary to use inside the HDF5 file.
    """

    __slots__ = ('_dict',)

    def __init__(
            self,
            dates: list[datetime],
            processes: int = 1,
            plot: bool = False,
        ) -> None:
        """
        Gets and interpolates (if needed) the STEREO positions given a list of needed dates.
        To get the corresponding positions, use the 'positions' property.
        Also converts the data to a dictionary to use inside the HDF5 file.

        Arguments:
            dates -- list[datetime.datetime]
                The dates for which the stereo position is needed.
            processes -- int (default: 1)
                The number of processes to use to get the positions.
            plot -- bool (default: False)
                Whether to plot the positions to visualize the goodness of fit.
        """

        # PARENT
        super().__init__(dates=dates, processes=processes, plot=plot)

        # EVAL lazy
        self._dict: dict[str, str | npt.NDArray[np.float32]] | None = None

    @property
    def dictionary(self) -> dict[str, str | npt.NDArray[np.float32]]:
        """
        Dictionary containing the STEREO position data and metadata.

        Returns:
            dict[str, str | npt.NDArray[np.float32]]
                The dictionary containing the STEREO B satellite positions data and metadata.
        """
        if self._dict is None: self._dict = self._to_dict()
        return self._dict

    def _to_dict(self) -> dict[str, str | npt.NDArray[np.float32]]:
        """
        Converts the STEREO positions to a dictionary.

        Returns:
            dict[str, str | npt.NDArray[np.float32]]
                The dictionary containing the STEREO B satellite positions data and metadata.
        """

        # DATA formatting
        info = {
            'data': self._positions,
            'unit': 'km',
            'description': (
                "The position of the STEREO B satellite during the observations in cartesian "
                "heliocentric coordinates.\nThe shape of the data is (N, 3) where N "
                "represents the time indexes for the data and the 3 the x, y, z position of the "
                "satellite.\n If some of the initial positions are not available, then they are "
                "interpolated using a cubic spline. Not necessary the case.\nIf the satellite "
                "position is known for the set of dates used (normally if N <= 413, all positions "
                "are the exact ones)."
            ),
        }
        return info
