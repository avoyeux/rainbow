"""
To convert the STEREO data to a dictionary.
"""
from __future__ import annotations

# IMPORTs local
from ..stereo import Stereo as Base

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs standard
    from datetime import datetime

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
            dates: list[datetime] | None = None,
            processes: int = 1,
            plot: bool = False,
        ) -> None:
        """
        Gets and interpolates (if needed) the STEREO positions and corresponding dates.
        To get the corresponding positions, use the 'positions' property.
        Use the 'dictionary' property to access the dictionary representation.

        Arguments:
            dates -- list[datetime.datetime] | None (default: None)
                The dates for which the STEREO position is needed. If None, the dates used are
                the STEREO dates directly, hence no fitting is done.
            processes -- int (default: 1)
                The number of processes to use to get the positions.
            plot -- bool (default: False)
                Whether to plot the positions to visualize the goodness of fit.
        """

        # PARENT
        super().__init__(dates=dates, processes=processes, plot=plot)

        # EVAL lazy
        self._dict: dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]] | None = None

    @property
    def dictionary(self) -> dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]:
        """
        Dictionary containing the STEREO position data and metadata.

        Returns:
            dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]:
                The dictionary containing the STEREO B satellite positions data and metadata.
        """
        if self._dict is None: self._dict = self._to_dict()
        return self._dict

    def _to_dict(self) -> dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]:
        """
        Converts the STEREO data to a dictionary.

        Returns:
            dict[str, dict[str, str | npt.NDArray[np.str_ | np.float32]]]:
                The dictionary containing the STEREO B satellite positions data and metadata.
        """

        positions = {
            'data': self.positions,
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
        dates = {
            'data': np.array(
                object=[date.strftime("%Y-%m-%dT%H-%M-%S") for date in self.dates],
                dtype='S19',
            ),
            'unit': 'none',
            'description': (
                "The dates for which the positions were computed. If the number of dates is equal "
                "to the number of cubes (normally <= 413), then no fitting was done and these "
                "dates are the exact dates of the STEREO acquisitions. Else, these are theoretical"
                " dates for which the corresponding positions were fitted."
            ),
        }

        # FORMAT
        info = {
            'STEREO dates': dates,
            'STEREO positions': positions,
        }
        return info  #type:ignore
