"""
To create the 3*3 contour plot.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.core.commands import Contour

# API public
__all__ = ['Contour']



if __name__ == '__main__':
    Contour(
        processes=4,
        verbose=5,
        flush=True,
    )
