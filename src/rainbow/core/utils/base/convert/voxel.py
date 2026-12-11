"""
To convert voxel coordinates to other reference systems.
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# IMPORTs local
from .base import Base

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt
    from ..border import Border

# API public
__all__ = ['Voxel']



class Voxel(Base):
    """
    To convert voxel coordinates to other reference frames.
    """

    __slots__ = ()

    def __init__(
            self,
            indices: npt.NDArray[np.uint16],
            date: str,
            dx: float,
            border: Border,
        ) -> None:
        """
        todo change docstring
        Converts voxel coordinates to other reference frames.

        Arguments:
            value -- Value[np.uint16]
                The coordinates of the voxels in the cube reference frame.
        """

        # PARENT
        super().__init__(
            date=date,
            dx=dx,
            border=border,
        )

        # PRIVATE
        self._indices: npt.NDArray[np.uint16] = indices

    def _to_indices(self) -> npt.NDArray[np.uint16]:
        """
        todo change docstring
        The coordinates of the voxels in the cube reference frame.
        The input is already in the right reference frame, hence returning the input.
        Basically a placeholder function.

        Returns:
            Value[np.uint16]
                The coordinates of the voxels in the cube reference frame.
        """
        return self._indices

    def _to_carrington(self) -> npt.NDArray[np.float32]:
        """
        The coordinates in carrington using the cartesian system.

        Returns:
            npt.NDArray[np.float32]
                The coordinates in carrington using the cartesian system.
        """

        carrington = self.indices * self.dx + self.border.minima
        return carrington.astype(np.float32)
