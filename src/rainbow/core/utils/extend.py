"""
To get the extended polynomial fit that touches the Sun's surface.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# IMPORTs local
from rainbow.types import Borders

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt

# API public
__all__ = ['Extend']



class Extend:
    """
    To get the extended polynomial fit that touches the Sun's surface.
    """

    def __init__(
            self,
            params: npt.NDArray[np.float64],
            borders: Borders,
            solar_r: float,
            dx: float,
            t_def: tuple[float, float] = (-0.2, 1.4),
            t_points: int = int(1e5),
        ) -> None:
        """
        Computes the fit indices and cartesian coordinates bordered by the Sun's surface.
        Use the 'cartesian' property to get the non-unique cartesian coordinates.
        Usw the 'indices' property to get the cube indices with the corresponding cube border
        information.

        Arguments:
            params -- npt.NDArray[np.float64]
                The polynomial coefficients.
            borders -- Borders
                The border information of the input parameters.
            solar_r -- float
                The radius of the Sun (in km).
            dx -- float
                The voxel resolution in km.
            t_def -- tuple[float, float]
                The time range to use for the fit.
            t_points -- int (default: int(1e5))
                The number of points to use for the fit.
        """

        # ARGs
        self._solar_r = solar_r
        self._params = params
        self._borders = borders
        self._dx = dx
        self._t_def = t_def
        self._t_points = t_points

        # RUN
        self._cartesian = self._run()
        self._indices = self._to_indices(self._cartesian)

    @property
    def cartesian(self) -> npt.NDArray[np.float32]:
        """
        Returns the cartesian coordinates of the cube voxels, bordered by the Sun's surface.
        These coordinates are not unique at all (there are 't_points' voxels).

        Returns:
            npt.NDArray[np.float32]
                The cartesian coordinates of the cube voxels, bordered by the Sun's surface.
                Has shape (3, t_points).
        """
        return self._cartesian

    @property
    def indices(self) -> tuple[npt.NDArray[np.uint16], Borders]:
        """
        Gives the final, unique cube indices and the corresponding new cube border values.

        Returns:
            tuple[npt.NDArray[np.uint16], Borders]
                The final, unique cube indices and the corresponding new cube border values.
        """
        return self._indices

    def _equation(self, t: npt.NDArray[np.float32], *coef: np.float64) -> npt.NDArray[np.float32]:
        """
        Polynomial function given a 1D ndarray and the polynomial coefficients. The polynomial
        order is defined before hand.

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
            t_fine: npt.NDArray[np.float32],
        ) -> npt.NDArray[np.float32]:
        """
        Gives the voxel indices of the polynomial fit.
        It has shape (3, t_points).

        Arguments:
            t_fine -- npt.NDArray[np.float32]
                The 1D array for which you want the polynomial results.

        Returns:
            npt.NDArray[np.float32]
                The voxel indices of the polynomial fit. Has shape (3, t_points).
        """

        # PARAMs
        params_x, params_y, params_z = self._params

        # COORDs
        x = self._equation(t_fine, *params_x)
        y = self._equation(t_fine, *params_y)
        z = self._equation(t_fine, *params_z)
        return np.stack([x, y, z], axis=0)

    def _to_cartesian(self, coords: npt.NDArray[np.int32 | np.float32]) -> npt.NDArray[np.float32]:
        """
        Gives the cartesian positions of the input voxels indices.

        Args:
            coords -- npt.NDArray[np.int32 | np.float32]
                The voxel indices of the cube voxels.

        Returns:
            npt.NDArray[np.float32]
                The corresponding cartesian positions in km.
        """

        new = coords.astype(np.float32, copy=True)

        # COORDs cartesian
        new = new * self._dx + self._borders.minima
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

    def _to_indices(self, cartesian: npt.NDArray[np.float32]) -> tuple[npt.NDArray[np.uint16], Borders]:
        """
        Gives the final, unique cube indices and the corresponding new cube border values.

        Args:
            cartesian -- npt.NDArray[np.float32]
                The cartesian positions of the cube voxels in km. Has shape (3, t_points).

        Returns:
            tuple[npt.NDArray[np.uint16], Borders]
                The final, unique cube indices and the corresponding new cube border values.
        """

        # INIT
        mins = cartesian.min(axis=1)
        borders = Borders(*[float(val) for val in mins])

        # INDICEs
        new = np.abs(cartesian - borders.minima) // self._dx # * abs() to be sure
        return np.unique(new.astype(np.uint16), axis=1), borders

    def _run(self) -> npt.NDArray[np.float32]:
        """
        Converts the fit params to the corresponding cartesian coordinates bordered by the Sun's
        surface.

        Returns:
            npt.NDArray[np.float32]
                The cartesian positions of the cube voxels bordered by the Sun's surface.
        """

        # COORDs cartesian
        t_fine = np.linspace(*self._t_def, num=self._t_points, dtype=np.float32)
        coords = self._to_coords(t_fine)
        unique = self._to_unique(coords)
        cartesian = self._to_cartesian(unique)

        # FILTER inside the Sun
        distance_sun_center = np.sqrt(cartesian[0]**2 + cartesian[1]**2 + cartesian[2]**2)  # in km
        sun_filter = distance_sun_center < self._solar_r

        # FILTER far from Sun
        x_filter = (cartesian[0] < - self._solar_r * 1.30) | (cartesian[0] > - self._solar_r * 0.90)
        y_filter = (cartesian[1] < - self._solar_r * 0.7) | (cartesian[1] > -self._solar_r * 0.02)
        z_filter = (cartesian[2] < - self._solar_r * 0.3) | (cartesian[2] > self._solar_r * 0.5)

        # FILTERs total
        to_filter = (x_filter | y_filter | z_filter | sun_filter)
        new_t = t_fine[~to_filter]

        # RANGE
        new_t = np.linspace(
            start=np.min(new_t),
            stop=np.max(new_t),
            num=self._t_points,
            dtype=np.float32,
        )

        # COORDs new
        coords = self._to_coords(t_fine=new_t)
        cartesian = self._to_cartesian(coords)
        return cartesian
