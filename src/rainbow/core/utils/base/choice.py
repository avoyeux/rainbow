"""
The possible choices when creating and fetching the data.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TypedDict, NotRequired

# API public
__all__ = ['Choice', 'Choices', 'Satellite', 'Integration']



class IntegrationDict(TypedDict):
    """
    What to create/fetch for a given integration time.
    """

    hours: NotRequired[int]  # integration time in hours. 0 for no integration
    voxel: NotRequired[bool]
    fit: NotRequired[list[int]] # fit orders to use


class ChoiceDict(TypedDict):
    """
    What to create/fetch for a given data type.
    """

    integration: NotRequired[list[IntegrationDict]]
    full: NotRequired[IntegrationDict]  # No need to set hours


class SatelliteDict(TypedDict):
    """
    What to create/fetch for a given satellite.
    """

    los: NotRequired[bool]
    pos: NotRequired[bool]


class ChoicesDict(TypedDict):
    """
    What data types to create/fetch.
    """

    raw: NotRequired[ChoiceDict]
    clean: NotRequired[ChoiceDict]
    sdo: NotRequired[SatelliteDict]
    stereo: NotRequired[SatelliteDict]


class Integration:
    """
    To setup the choices for a given integration time.
    """

    __slots__ = ('hours', 'voxel', 'fit', '_bool')

    def __init__(
            self,
            choice: IntegrationDict,
        ) -> None:
        """
        Sets up the choices for a given integration time.

        Arguments:
            choice -- IntegrationDict
                The choices for the integration time.
        """

        self.hours = choice.get('hours', 0)
        self.voxel = choice.get('voxel', False)
        self.fit = choice.get('fit', [])

        # CACHE bool result
        self._bool = bool(self.voxel) or bool(self.fit)

    def __bool__(self) -> bool:
        """
        Whether any data was chosen by the choice.

        Returns:
            bool
                Whether any data was chosen by the choice.
        """
        return self._bool


class Choice:
    """
    To setup the choices for a given voxel data type.
    """

    __slots__ = ('full', 'integration', '_bool')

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

        self.full = Integration(choice.get('full', {}))
        self.integration = [
            Integration(integration)
            for integration in choice.get('integration', [])
        ]

        # CACHE bool result
        self._bool = bool(self.integration) or bool(self.full)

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
