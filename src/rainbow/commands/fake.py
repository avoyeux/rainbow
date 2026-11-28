"""
To create fake STEREO and SDO masks based on the original data to see visualize the no duplicates
processing.
"""

# IMPORTs local
from rainbow.core.commands import Fake

# API public
__all__ = ['Fake']



if __name__ == '__main__':
    Fake(
        processes=4,
        verbose=5,
        flush=True,
    )
