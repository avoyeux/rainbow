"""
To project the created volumes on the SDO field of view plane.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.core.commands import Project

# API public
__all__ = ['Project']



if __name__ == '__main__':
    Project(
        name='test',
        integration_time=[6],
        polynomial_order=[4],
        choices=['sdo image', 'no duplicates', 'envelope', 'full integration'],
        warp_integration_type='mean',
        processes=4,
        verbose=5,
        flush=True,
    )

