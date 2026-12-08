"""
The possible choices when creating and fetching the data.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TypedDict

# API public
__all__ = ['Choice', 'Choices', 'Satellite']



class ChoiceDict(TypedDict):
    """
    What to create/fetch for a given data type.
    """

    voxel: bool
    full: bool
    fit: list[int]  # fit orders to use
    integration: list[int]  # integration time in hours. -1 for full integration


class SatelliteDict(TypedDict):
    """
    What to create/fetch for a given satellite.
    """

    los: bool
    pos: bool


class ChoicesDict(TypedDict):
    """
    What data types to create/fetch.
    """

    raw: ChoiceDict
    clean: ChoiceDict
    sdo: SatelliteDict
    stereo: SatelliteDict


class Choice:
    """
    To setup the choices for a given voxel data type.
    """

    __slots__ = ('voxel', 'fit', 'full', 'integration', '_bool')

    def __init__(
            self,
            choice: ChoiceDict,
        ) -> None:
        """
        Sets up the choices for a given voxel data type.

        Arguments:
            choice -- ChoiceDict
                The choices for the voxel data type.
        """

        self.voxel = choice.get('voxel', False)
        self.fit = choice.get('fit', [])
        self.full = choice.get('full', False)
        self.integration = choice.get('integration', [])

        # CACHE bool result
        self._bool = self.voxel or bool(self.fit) or bool(self.integration) or self.full

    def __bool__(self) -> bool:
        """
        Whether any data was chosen by the choice.

        Returns:
            bool
                Whether any data was chosen by the choice.
        """
        return self._bool


class Satellite:
    """
    To setup the choices for a given satellite.
    """

    __slots__ = ('los', 'pos', '_bool')

    def __init__(self, satellite: SatelliteDict) -> None:
        """
        Sets up the choices for a given satellite.

        Arguments:
            satellite -- SatelliteDict
                The choices for the satellite.
        """

        self.los = satellite.get('los', False)
        self.pos = satellite.get('pos', False)

        # CACHE bool result
        self._bool = self.los or self.pos

    def __bool__(self) -> bool:
        """
        Whether any data was chosen by the choice.

        Returns:
            bool
                Whether any data was chosen by the choice.
        """
        return self._bool


class Choices:
    """
    To setup all the choices for the data creating, fetching and visualization.
    """

    __slots__ = ('raw', 'clean', 'sdo', 'stereo')

    def __init__(
            self,
            choices: ChoicesDict,
        ) -> None:
        """
        Sets up all the choices for the data creating, fetching and visualization.

        Arguments:
            choices -- ChoicesDict
                The choices for the data creating, fetching and visualization.
        """

        self.raw = Choice(choices.get('raw', {}))
        self.clean = Choice(choices.get('clean', {}))
        self.sdo = Satellite(choices.get('sdo', {}))
        self.stereo = Satellite(choices.get('stereo', {}))
