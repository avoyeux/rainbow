"""
The TypedDicts representing the data choices one can do.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TypedDict, NotRequired

# API public
__all__ = ['IntegrationDict', 'ChoiceDict', 'SatelliteDict', 'ChoicesDict']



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
