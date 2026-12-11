"""
To convert the fit results to other reference frames.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np
import sunpy.coordinates as sc
import astropy.coordinates as ac
from astropy import units as u

# IMPORTs local
from .base import Base
from ..border import Border

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt

# API public
__all__ = ['Fit']



class Fit(Base):
    """
    To convert fit parameters to other reference frames.
    Also extends the fit to stop at the Sun's surface.
    """

    slots = ()

    def __init__(
            self,
            params: npt.NDArray[np.float64],
            date: str,
            dx: float,
            border: Border,
            points: int = int(1e5),
            t_def: tuple[float, float] = (-0.2, 1.4),
            solar_r: float = 6.96e5,
        ) -> None:
        """
        todo change docstring
        Converts the fits parameters to other reference frames.

        Arguments:
            value -- Value[np.float64]
                The fit parameters.
            points -- int (default: int(1e5))
                The number of points to use in the fit.
        """

        # PARENT
        super().__init__(
            date=date,
            dx=dx,
            border=border,
        )

        # PRIVATE
        self._carrington: npt.NDArray[np.float32] = self._run(
            params=params,
            points=points,
            t_def=t_def,
            solar_r=solar_r,
        )

    def _to_carrington(self) -> npt.NDArray[np.float32]:
        """
        The coordinates in carrington using the cartesian system.
        The input is already in the right reference frame, hence returning the input.
        Basically a placeholder function.

        Returns:
            npt.NDArray[np.float32]
                The coordinates in carrington using the cartesian system.
        """
        return self._carrington

    def _to_indices(self) -> npt.NDArray[np.uint16]:
        """
        todo change docstring
        The coordinates of the voxels in the cube reference frame.

        Returns:
            Value[np.uint16]
                The coordinates of the voxels in the cube reference frame.
        """

        # INIT
        mins = self.carrington.min(axis=1)
        self.border = Border(
            xt_min=float(mins[0]),
            yt_min=float(mins[1]),
            zt_min=float(mins[2]),
        )
        
        # INDICEs
        new = np.abs(self.carrington - self.border.minima) // self.dx # * abs() to be sure
        return np.unique(new.astype(np.uint16), axis=1)

    def _equation(self, t: npt.NDArray[np.float32], *coef: np.float64) -> npt.NDArray[np.float32]:
        """
        Polynomial function given a 1D ndarray and the polynomial coefficients. The polynomial
        order is defined beforehand.

        Args:
            t -- npt.NDArray[np.float32]
                The 1D array for which you want the polynomial results.
            coef -- np.float64
                The coefficient(s) for the polynomial in the order a_0 + a_1 * t
                a_2 * t**2 + ...

        Returns:
            npt.NDArray[np.float32]
                The polynomial results.
        """

        # INIT
        result: npt.NDArray[np.float64] = 0  #type:ignore

        # POLYNOMIAL
        for i, val in enumerate(coef): result += val * t**i
        return result.astype(np.float32)

    def _to_coords(
            self,
            params: npt.NDArray[np.float64],
            t_fine: npt.NDArray[np.float32],
        ) -> npt.NDArray[np.float32]:
        """
        Gives the voxel indices of the polynomial fit.
        It has shape (3, t_points).

        Arguments:
            params -- npt.NDArray[np.float64]
                The polynomial coefficients for the x, y, and z axes.
            t_fine -- npt.NDArray[np.float32]
                The 1D array for which you want the polynomial results.

        Returns:
            npt.NDArray[np.float32]
                The voxel indices of the polynomial fit. Has shape (3, t_points).
        """

        # PARAMs
        params_x, params_y, params_z = params

        # COORDs
        x = self._equation(t_fine, *params_x)
        y = self._equation(t_fine, *params_y)
        z = self._equation(t_fine, *params_z)
        return np.stack([x, y, z], axis=0)

    def _get_carrington(
            self,
            coords: npt.NDArray[np.int32 | np.float32],
        ) -> npt.NDArray[np.float32]:
        """
        todo change docstring
        Gives the cartesian positions of the input voxels indices.

        Args:
            coords -- npt.NDArray[np.int32 | np.float32]
                The voxel indices of the cube voxels.
            value -- Value[np.float64]
                The fit parameters with the border information of the cube voxels.

        Returns:
            npt.NDArray[np.float32]
                The corresponding cartesian positions in km.
        """

        new = coords.astype(np.float32, copy=True)

        # COORDs cartesian
        new = new * self.dx + self.border.minima
        return new

    def _to_unique(self, coords: npt.NDArray[np.float32]) -> npt.NDArray[np.int32]:
        """
        Converts the input positions to unique integer values.
        Used to get the cube indices in the volume defined by the initial borders (can have
        negative values).

        Args:
            coords -- npt.NDArray[np.float32]
                The indices of the cube voxels.

        Returns:
            npt.NDArray[np.int32]
                The unique cube indices in the volume defined by the initial borders.
        """

        new = np.rint(coords, dtype=np.int32)
        return np.unique(new, axis=1)

    def _run(
            self,
            params: npt.NDArray[np.float64],
            points: int,
            t_def: tuple[float, float],
            solar_r: float,
        ) -> npt.NDArray[np.float32]:
        """
        todo change docstring
        Converts the fit params to the corresponding cartesian coordinates bordered by the Sun's
        surface.

        Args:
            value -- Value[np.float64]
                The fit parameters with the border information of the cube voxels.
            points -- int
                The number of points to use for the cartesian coordinates.

        Returns:
            npt.NDArray[np.float32]
                The cartesian positions of the cube voxels bordered by the Sun's surface.
        """

        # COORDs cartesian
        t_fine = np.linspace(*t_def, num=points, dtype=np.float32)
        coords = self._to_coords(params, t_fine)
        unique = self._to_unique(coords)
        cartesian = self._get_carrington(unique)

        # FILTER inside the Sun
        distance_sun_center = np.sqrt(cartesian[0]**2 + cartesian[1]**2 + cartesian[2]**2)  # in km
        sun_filter = distance_sun_center < solar_r

        # FILTER far from Sun
        x_filter = (cartesian[0] < - solar_r * 1.30) | (cartesian[0] > - solar_r * 0.90)
        y_filter = (cartesian[1] < - solar_r * 0.7) | (cartesian[1] > -solar_r * 0.02)
        z_filter = (cartesian[2] < - solar_r * 0.3) | (cartesian[2] > solar_r * 0.5)

        # FILTERs total
        to_filter = (x_filter | y_filter | z_filter | sun_filter)
        new_t = t_fine[~to_filter]

        # RANGE
        new_t = np.linspace(
            start=np.min(new_t),
            stop=np.max(new_t),
            num=points,
            dtype=np.float32,
        )

        # COORDs new
        coords = self._to_coords(params, new_t)
        cartesian = self._get_carrington(coords)
        return cartesian
