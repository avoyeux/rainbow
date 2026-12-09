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
        points=100_000,
        no_feet=True,
        compression_lvl=9,
        processes=4,
        verbose=5,
        flush=True,
    )
