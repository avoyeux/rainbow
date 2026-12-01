"""
The possible choices when creating and fetching the data.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TypedDict

# API public
__all__ = ['Choice', 'Choices']



class Choice(TypedDict):
    """
    What to create/fetch for a given data type.
    """

    voxel: bool
    fit: bool
    integration: list[int]


class Choices(TypedDict):
    """
    What data types to create/fetch.
    """

    raw: Choice
    clean: Choice
    los_sdo: bool
    los_stereo: bool
