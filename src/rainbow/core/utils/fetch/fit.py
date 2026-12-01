"""
To store dataclasses related to the saving and formatting of the volumetric protuberance
information.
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
    from h5py import Dataset

    # IMPORTs local
    from ..base import Border

# API public
__all__ = ['Fit', 'UniqueFit']



class Base:
    """
    To store the base information for the polynomial fit.
    """

    __slots__ = ('order', 'integration', 'border', '_data')

    def __init__(self, order: int, integration: int, border: Border, data: Dataset) -> None:
        """
        Stores the base information of a polynomial fit.

        Arguments:
            order -- int
                The polynomial fit order.
            integration -- int
                The integration time in hours.
            data -- Dataset
                The polynomial fit parameters with shape (4, n_parameters).
        """

        # PUBLIC
        self.order = order
        self.integration = integration
        self.border = border

        # PRIVATE
        self._data = data


class Fit(Multiple[np.float64], Base):
    """
    To store the polynomial fit parameters for a dataset with multiple cubes.
    """

    __slots__ = ()

    def __init__(self, order: int, integration: int, border: Border, params: Dataset) -> None:
        """
        Stores the polynomial fit parameters for a dataset with multiple cubes.

        Args:
            order -- int
                The polynomial fit order.
            integration -- int
                The integration time in hours.
            border -- Border
                The border information of the cube.
            params -- Dataset
                The polynomial fit parameters with shape (4, n_parameters).
        """
        super().__init__(order=order, integration=integration, border=border, data=params)


class UniqueFit(Unique[np.float64], Base):
    """
    To store the polynomial fit parameters for a dataset with a single cube.
    """

    __slots__ = ()

    def __init__(self, order: int, integration: int, border: Border, params: Dataset) -> None:
        """
        Stores the polynomial fit parameters for a dataset with a single cube.

        Args:
            order -- int
                The polynomial fit order.
            integration -- int
                The integration time in hours.
            border -- Border
                The border information of the cube.
            params -- Dataset
                The polynomial fit parameters with shape (3, n_parameters).
        """
        super().__init__(order=order, integration=integration, border=border, data=params)
