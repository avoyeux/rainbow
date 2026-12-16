"""
To store a dataset information.
"""
from __future__ import annotations

# IMPORTs standard
from abc import ABC, abstractmethod

# IMPORTs local
from .convert import Voxel, Fit as VFit, Base as VBase

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy as np
    import numpy.typing as npt
    from h5py import Dataset

    # IMPORTs local
    from .border import Border

# API public
__all__ = ['Base', 'Data', 'Fit']



class Base[T: np.generic](ABC):
    """
    Base class to store a dataset information.
    The data can be of shape (4, n_values) or (3, n_values).
    todo add picklable support
    """

    __slots__ = ('_data', 'border', '_date', 'dx')

    def __init__(
            self,
            data: Dataset | npt.NDArray[T],
            border: Border,
            date: str | npt.NDArray[np.str_] | Dataset,
            dx: float,
        )  -> None:
        """
        Stores the dataset information.
        Contains the values and the corresponding information.
        The values can be of shape (4, n_values) or (3, n_values).

        Arguments:
            data -- Dataset | npt.NDArray[T]
                The values with shape (4, n_values) or (3, n_values).
            border -- Border
                The border information of the data.
            date -- str | npt.NDArray[np.str_] | Dataset
                The date observation of the data set. Same format as header['DATE_OBS'].
                If a dataset, it is expected to have shape (n_values,) and to be of dtype str.
            dx -- float
                The grid spacing of the data (in km).
        """

        # PUBLIC
        self.dx = dx
        self.border = border

        # PRIVATE
        self._data = data
        self._date = date

    @abstractmethod
    def __getitem__(self, item: int) -> VBase:
        """
        The values for a single time index.

        Arguments:
            item -- int
                The time index for which to fetch the data values.

        Returns:
            VBase
                The data values of the specified time index, with the corresponding information.
        """
        ...

    def _get_item(self, item: int) -> tuple[npt.NDArray[T], str]:
        """
        Get the values and date for a single time index.

        Arguments:
            item -- int
                The time index for which to fetch the data values.

        Returns:
            tuple[npt.NDArray[T], str]
                The data values of the specified time index, with the corresponding information.
        """

        if self._data.shape[0] == 4:
            data_filter = self._data[0, ...] == item
            values = self._data[data_filter]
            date: str = self._date[item]
        else:
            values = self._data[...]
            date: str = self._date if isinstance(self._date, str) else self._date[...]  #type:ignore
        return values, date


class Data(Base[np.uint16]):
    """
    To store a dataset information with the values and corresponding border information.
    The values can be of shape (4, n_values) or (3, n_values).
    """

    __slots__ = ('_carrington')

    def __init__(
            self,
            data: Dataset | npt.NDArray[np.uint16],
            border: Border,
            date: str | npt.NDArray[np.str_] | Dataset,
            dx: float,
        )  -> None:
        """
        Storing the dataset information.
        Contains the values and the corresponding information.
        The values can be of shape (4, n_values) or (3, n_values).
        The 'carrington' property can be used to directly get the carrington coordinates for all
        the data (in the cartesian system).

        Arguments:
            data -- Dataset | npt.NDArray[np.uint16]
                The values with shape (4, n_values) or (3, n_values).
            border -- Border
                The border information of the data.
            date -- str | npt.NDArray[np.str_] | Dataset
                The date observation of the data set. Same format as header['DATE_OBS'].
                If a dataset, it is expected to have shape (n_values,) and to be of dtype str.
            dx -- float
                The grid spacing of the data (in km).
        """

        # PARENT
        super().__init__(data, border, date, dx)

        # EVAL lazy
        self._carrington: npt.NDArray[np.float32] | None = None

    def __getitem__(self, item: int) -> Voxel:
        """
        The values for a single time index.

        Arguments:
            item -- int
                The time index for which to fetch the data values.

        Returns:
            Voxel
                The data values of the specified time index, with the corresponding information.
        """

        values, date = self._get_item(item)
        voxel = Voxel(
            indices=values,
            date=date,
            dx=self.dx,
            border=self.border,
        )
        return voxel

    @property
    def carrington(self) -> npt.NDArray[np.float32]:
        """
        Carrington positions of the input voxels.

        Returns:
            npt.NDArray[np.float32]
                The carrington positions of the input voxels. The shape is either (4, n_values)
                or (3, n_values), representing t, x, y, z coordinates.
        """

        if self._carrington is None:
            cartesian = self._data.astype(np.float32)
            if self._data.shape[0] == 4:
                cartesian[1:, ...] = cartesian[1:, ...] * self.dx + self.border.minima
            else:
                cartesian = cartesian * self.dx + self.border.minima
            self._carrington = cartesian
        return self._carrington


class Fit(Base[np.float64]):
    """
    To store the polynomial fit parameters and corresponding border information.
    """

    __slots__ = ()

    def __init__(
            self,
            data: Dataset | npt.NDArray[np.float64],
            border: Border,
            date: str | npt.NDArray[np.str_] | Dataset,
            dx: float,
        )  -> None:
        """
        Storing the dataset information.
        Contains the values and the corresponding information.
        The values can be of shape (4, n_values) or (3, n_values).

        Arguments:
            data -- Dataset | npt.NDArray[np.uint16]
                The values with shape (4, n_values) or (3, n_values).
            border -- Border
                The border information of the data.
            date -- str | npt.NDArray[np.str_] | Dataset
                The date observation of the data set. Same format as header['DATE_OBS'].
                If a dataset, it is expected to have shape (n_values,) and to be of dtype str.
            dx -- float
                The grid spacing of the data (in km).
        """
        super().__init__(data, border, date, dx)

    def __getitem__(self, item: int) -> VFit:
        """
        The values for a single time index.

        Arguments:
            item -- int
                The time index for which to fetch the data values.

        Returns:
            VFit
                The polynomial fit parameters of the specified time index, with the corresponding
                information.
        """

        values, date = self._get_item(item)
        fit = VFit(
            params=values,
            date=date,
            dx=self.dx,
            border=self.border,
        )
        return fit
