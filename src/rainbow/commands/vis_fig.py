"""
To create the figures using the created 'vis' png frames.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.config import config
from rainbow.core.commands import VisFig

# API public
__all__ = ['VisFig']



if __name__ == '__main__':
    VisFig(
        name='test',
        folders=[config.dir.tmp],
        px=720,
        extension='.png',
        processes=4,
        verbose=5,
        flush=True,
    )
