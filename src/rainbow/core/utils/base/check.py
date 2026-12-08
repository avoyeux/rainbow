"""
Functions to checks some of the basic conditions.
"""
from __future__ import annotations

# IMPORTs local
from .choice import Choices

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs local
    from rainbow.typing import VisTypes, ChoicesDict

# API public
__all__ = ['Check']



class Check:
    """
    To check the validity of different repository wide objects.
    """

    @staticmethod
    def choices(choices: ChoicesDict, add: VisTypes = []) -> Choices:
        """
        Checks the validity of the chosen choices dict.
        Returns the corresponding initialized 'Choices' class instances.

        Arguments:
            choices -- ChoicesDict
                The choices dict to check.
            add -- VisTypes (default: [])
                Additional boolean choices (e.g. ['sun']).

        Raises:
            ValueError: If any choice is invalid.

        Returns:
            Choices
                The initialized choices class.
        """

        # COMPLEX data
        fancy = ['raw', 'clean']
        fancy_keys = ['voxel', 'fit', 'integration']
        fancy_types = [bool, bool, list]

        # SATELLITEs
        satellites = ['sdo', 'stereo']
        sat_keys = ['los', 'pos']

        # ALL keys
        keys = fancy + satellites + add

        # ALL check
        for k1, v1 in choices.items():
            # KEY check
            if k1 not in keys:
                raise ValueError(
                    f"Choices argument {k1} not recognized.\n"
                    f"Valid choices are ['{'\', \''.join(keys)}']."
                )

            # COMPLEX case
            if k1 in fancy:
                # VALUE check
                if not isinstance(v1, dict):
                    raise ValueError(
                        f"Choices argument {k1} must be a dictionary.\n"
                        f"Valid keys are ['{'\', \''.join(fancy_keys)}']."
                    )

                # TYPE check
                for i, v2 in enumerate(v1.values()):
                    if not isinstance(v2, fancy_types[i]):
                        raise ValueError(
                            f"Choices argument {k1} value {v2} must be a type {fancy_types[i]}\.\n"
                        )

            # SATELLITEs case
            if k1 in satellites:
                # VALUE check
                if v1 not in sat_keys:
                    raise ValueError(f"Choices argument {k1} must be {satellites}.")

                # TYPE check
                if not isinstance(v1, bool):
                    raise ValueError(f"Choices argument {k1} must be a boolean.")

            # ADD check
            if k1 in add and not isinstance(v1, bool):
                raise ValueError(f"Added argument {k1} must be a boolean.")

        # SAVE
        formatted = Choices(choices=choices)
        return formatted
