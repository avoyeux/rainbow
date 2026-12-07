"""
The possible choices when creating and fetching the data.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TypedDict, Literal

# API public
__all__ = ['ChoiceType', 'ChoicesType', 'Choice', 'Choices']



class ChoiceType(TypedDict):
    """
    What to create/fetch for a given data type.
    """

    voxel: bool
    fit: bool
    integration: list[int]  # integration time in hours. -1 for full integration


class ChoicesType(TypedDict):
    """
    What data types to create/fetch.
    """

    raw: ChoiceType
    clean: ChoiceType
    los_sdo: bool
    los_stereo: bool
    pos: Literal['sdo', 'stereo', False]


class Choice:
    """
    To setup the choices for a given voxel data type.
    """

    __slots__ = ('voxel', 'fit', 'integration', '_bool')

    def __init__(
            self,
            choice: ChoiceType,
        ) -> None:
        """
        Sets up the choices for a given voxel data type.

        Arguments:
            choice -- ChoiceType
                The choices for the voxel data type.
        """

        self.voxel = choice.get('voxel', False)
        self.fit = choice.get('fit', False)
        self.integration = choice.get('integration', [])

        # CACHE bool result
        self._bool = self.voxel or self.fit or bool(self.integration)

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

    __slots__ = ('raw', 'clean', 'los_sdo', 'los_stereo', 'pos')

    def __init__(
            self,
            choices: ChoicesType,
        ) -> None:
        """
        Sets up all the choices for the data creating, fetching and visualization.

        Arguments:
            choices -- ChoicesType
                The choices for the data creating, fetching and visualization.
        """

        self.raw = Choice(choices.get('raw', {}))
        self.clean = Choice(choices.get('clean', {}))
        self.los_sdo = choices.get('los_sdo', False)  #? keep as bool ?
        self.los_stereo = choices.get('los_stereo', False)
        self.pos = choices.get('pos', False)
