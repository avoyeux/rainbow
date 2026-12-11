"""
todo add docstring
"""
from __future__ import annotations

# IMPORTs standard
from abc import ABC, abstractmethod

# IMPORTs third-party
import numpy as np
import sunpy.coordinates as sc
import astropy.coordinates as ac
from astropy import units as u

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt

    # IMPORTs local
    from ..border import Border

# API public
__all__ = ['Base']



class Base(ABC):
    """
    Base class to get the coordinates in the different reference frames.
    """

    __slots__ = (
        'date', 'dx', 'border',
        '_indices', '_cartesian', '_carrington',
    )

    def __init__(
            self,
            date: str,
            dx: float,
            border: Border,
        ) -> None:
        """
        todo change docstring
        Base template for the coordinates in different reference frames.

        Arguments:
            date -- str
                The date of the data.
        """

        # PUBLIC
        self.dx = dx
        self.date = date
        self.border = border

        # EVAL lazy
        self._indices: npt.NDArray[np.uint16] | None = None
        self._cartesian: npt.NDArray[np.float32] | None = None
        self._carrington: npt.NDArray[np.float32] | None = None

    @abstractmethod
    def _to_carrington(self) -> npt.NDArray[np.float32]: ...

    @abstractmethod
    def _to_indices(self) -> npt.NDArray[np.uint16]: ...

    @property
    def indices(self) -> npt.NDArray[np.uint16]:
        """
        The coordinates of the voxels in the cube reference frame.

        Returns:
            npt.NDArray[np.uint16]
                The coordinates of the voxels in the cube reference frame.
        """

        if self._indices is None: self._indices = self._to_indices()
        return self._indices

    @property
    def cartesian(self) -> npt.NDArray[np.float32]:
        """
        The cartesian coordinates in Heliocentric Inertial system (in km).

        Returns:
            npt.NDArray[np.float32]
                The cartesian coordinates in Heliocentric Inertial system (in km).
        """

        if self._cartesian is None: self._cartesian = self._to_cartesian()
        return self._cartesian

    @property
    def carrington(self) -> npt.NDArray[np.float32]:
        """
        The carrington coordinates in cartesian system (in km).

        Returns:
            npt.NDArray[np.float32]
                The carrington coordinates in cartesian system (in km).
        """

        if self._carrington is None: self._carrington = self._to_carrington()
        return self._carrington

    def _to_cartesian(self) -> npt.NDArray[np.float32]:
        """
        The cartesian coordinates in Heliocentric Inertial system (in km).

        Returns:
            npt.NDArray[np.float32]
                The cartesian coordinates in Heliocentric Inertial system (in km).
        """

        coords = sc.frames.HeliographicCarrington(
            *self.carrington,
            unit=u.km,
            representation_type='cartesian',
            obstime=self.date,
            observer='self',
        ).transform_to(sc.frames.HeliocentricInertial())
        return coords.cartesian.xyz.value.astype(np.float32)
