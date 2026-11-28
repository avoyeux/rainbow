"""
Code to create the HDF5 files containing the cubes and their corresponding metadata.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.core.commands import Create

# API public
__all__ = ['Create']



if __name__ == '__main__':
    Create(
        filename='test.h5',
        integration_time=[6],
        polynomial_points=100_000,
        polynomial_order=[4],
        no_feet=True,
        full=False,
        compression_lvl=9,
        processes=4,
        verbose=5,
        flush=True,
    )
