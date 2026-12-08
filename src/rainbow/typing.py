"""
File to save the types used globally inside this project.
"""
from __future__ import annotations

# IMPORTs standard
from typing import TYPE_CHECKING, Any, Literal
if TYPE_CHECKING:
    import queue
    import multiprocessing.shared_memory
    import multiprocessing.sharedctypes

    # IMPORTs local
    from rainbow.core.utils.base.choice import ChoiceDict, ChoicesDict, SatelliteDict

    # TYPEs
    type ImageExtension = Literal['.png', '.pdf']
    type VoxelAlias = Any
    type JsLinkAlias = Any
    type CounterType[T] = multiprocessing.sharedctypes.Synchronized[T]
    type QueueType[T] = queue.Queue[T]
    type SharedMemoryType = multiprocessing.shared_memory.SharedMemory
    type VisTypes = list[Literal['sun', 'all']]
    type FileMode = Literal['r', 'w']

# API public
__all__ = [
    'VoxelAlias', 'JsLinkAlias',
    'CounterType', 'QueueType',
    'SharedMemoryType',
    'ImageExtension', 'FileMode' 
    'VisTypes',
    'ChoiceDict', 'ChoicesDict', 'SatelliteDict',
]
