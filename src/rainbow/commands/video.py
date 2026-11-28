"""
Code to create a video from a given set of images.
Code is added here only to keep the same repository structure. That being said the class used is
directly fetched from the 'common' personal package.
"""
from __future__ import annotations

# IMPORTs personal
from common import PngToVideo as Video

# IMPORts local
from rainbow.config import config

# API public
__all__ = ['Video']



if __name__ == '__main__':
    Video(
        video_name='test.mp4',
        png_dir=config.dir.tmp,
        output_dir=config.dir.tmp,
        fps=32,
        crf=18,
        png_pattern='frame%04d.png',
        threads=4,
    )
