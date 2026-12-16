"""
todo add docstring
"""
from __future__ import annotations

# IMPORTs third-party
import numpy as np

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORT third-party
    import numpy.typing as npt

# API public
__all__ = ['Coo']



class Coo[T: np.uint16 | np.float32]:
    # todo add docstring

    __slots__ = ('coords', 'values', 'dtype')

    def __init__(
            self,
            coords: npt.NDArray[T],
            values: int | npt.NDArray[np.uint8],
        ) -> None:
        #todo add docstring

        #todo add types and dims checks here ?

        # ARGs
        self.coords = coords
        self.values = values
        self.dtype = coords.dtype

    @classmethod
    def from_numpy(
            cls: type[Coo[np.uint16]],
            data: npt.NDArray[np.uint8],
            fill: int | None = None,
        ) -> Coo[np.uint16]:
        #todo add docstring

        coords: npt.NDArray[np.uint16] = np.stack(
            arrays=np.nonzero(data),
            axis=0,
            dtype=np.uint16,
        )
        values = data[data != 0] if fill is None else fill
        return cls(coords, values)

    @classmethod
    def stack(
            cls,
            data: tuple[Coo[T], ...],
        ) -> Coo[T]:
        #todo add docstring
        #todo add types and dims checks

        # NEW
        ax1_sum = sum(coo.coords.shape[1] for coo in data)
        values = cls._new_values(data, ax1_sum)
        coords = np.empty(
            shape=(data[0].coords.shape[0] + 1, ax1_sum),
            dtype=data[0].dtype,
        )
        for i, coo in enumerate(data):
            section = slice(i * coo.coords.shape[1], (i + 1) * coo.coords.shape[1])
            coords[0, section] = i
            coords[1:, section] = coo.coords
        return cls(coords, values)

    @staticmethod
    def _new_values(data: tuple[Coo[T], ...], ax1_sum: int) -> int | npt.NDArray[np.uint8]:
        # todo add docstring

        are_int = all(isinstance(coo.values, int) for coo in data)

        # VALUEs same
        if are_int and all(coo.values == data[0].values for coo in data): return data[0].values

        # VALUEs different
        new_values = np.empty(
            shape=(ax1_sum,),
            dtype=np.uint8,
        )
        for i, coo in enumerate(data):
            new_values[i * coo.coords.shape[1]: (i + 1) * coo.coords.shape[1]] = coo.values
        return new_values

    def add(self, others: tuple[Coo[T], ...]) -> None:
        #todo add docstring
        #todo add types and dims checks.

        # DATA
        data = (self, *others)

        # NEW
        ax1_sum = sum(coo.coords.shape[1] for coo in data)
        values = self._new_values(data, ax1_sum)
        coords = np.concatenate([coo.coords for coo in data], axis=1, dtype=self.dtype)

        # UPDATE
        self.coords = coords
        self.values = values
