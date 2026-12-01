"""
To fetch all the data from the .h5 file.
"""
from __future__ import annotations

# IMPORTs local
from rainbow.config import config
from .data import Data, UniqueData
from ..base import Border



class All:
    # todo add docstring
    # todo add slots

    def __init__(
            self,
            integration: int,
            
        ) -> None:
        # todo add docstring

        pass



# class AllData:
#     # todo add docstring


#     def __init__(self, )

#     all_data: DataPointer | None = field(default=None, init=False)
#     no_duplicates: DataPointer | None = field(default=None, init=False)
#     full_integration_all_data: UniqueDataPointer | None = field(default=None, init=False)
#     full_integration_no_duplicates: UniqueDataPointer | None = field(default=None, init=False)
#     integration: list[DataPointer] | None = field(default=None, init=False)
#     line_of_sight: DataPointer | None = field(default=None, init=False)