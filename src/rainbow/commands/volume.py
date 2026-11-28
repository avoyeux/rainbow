"""
To create the volume plot containing the cubes voxels volume range and the mask surface area for
STEREO and SDO.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.core.commands import Volume

# API public
__all__ = ['Volume']



if __name__ == '__main__':
    Volume(
        integration=1,
        extension='.pdf',
        processes=4,
        verbose=5,
        flush=True,
    )
