"""
To visualize the HDF5 volumetric data in 3D.
Uses the k3d library inside a jupyter notebook.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.core.commands import Vis

# API public
__all__ = ['Vis']



if __name__ == '__main__':
    Vis(
        name='test',
        time_interval=6,
        polynomial_order=[4],
        choices= {
            'sun': True,
            'no duplicate': True,
            'no duplicate integration': {'data': False, 'fit': False},
        },
        offscreen=True,
        px=720,
        compression_level=9,
        verbose=5,
        flush=True,
    )
