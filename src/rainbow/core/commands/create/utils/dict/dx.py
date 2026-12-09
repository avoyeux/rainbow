"""
To convert the voxel resolution data and metadata to a corresponding dictionary.
"""
from __future__ import annotations

# API public
__all__ = ['Dx']



class Dx:
    """
    To store the voxel resolution information for a cube.
    Also converts the data to a dictionary to use inside the HDF5 file.
    """

    __slots__ = ('dx', '_dict')

    def __init__(self, dx: float) -> None:
        """
        To store the voxel resolution data and metadata to a corresponding dictionary.

        Arguments:
            dx -- float
                The voxel resolution in kilometers.
        """

        # PUBLIC
        self.dx = dx

        # LAZY eval
        self._dict: dict[str, float | str] | None = None

    @property
    def dictionary(self) -> dict[str, float | str]:
        """
        To get the dictionary representation of the voxel resolution information.

        Returns:
            dict[str, float | str]
                The voxel resolution information.
        """

        if self._dict is None: self._dict = self._to_dict()
        return self._dict

    def _to_dict(self) -> dict[str, float | str]:
        """
        To convert the voxel resolution data and metadata to a corresponding dictionary.

        Returns:
            dict[str, float | str]
                The voxel resolution information.
        """

        dx = {
            'data': self.dx,
            'unit': 'km',
            'description': "The voxel resolution in kilometers.",
        }
        return dx
