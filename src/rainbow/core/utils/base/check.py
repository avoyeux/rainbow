"""
Functions to checks some of the basic conditions.
"""
from __future__ import annotations

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs local
    from rainbow.typing import VisTypes
    from .choice import ChoicesType, Choices

# API public
__all__ = ['Check']



class Check:
    # todo add docstring

    @staticmethod
    def choices(choices: ChoicesType, add: VisTypes = []) -> Choices:
        """
        Checks the validity of the chosen choices dict.
        Returns the corresponding initialized 'Choices' class instances.

        Arguments:
            choices -- ChoicesType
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

        # POSITION satellites
        pos = ['pos']
        satellites = ['sdo', 'stereo', False]

        # LINE OF SIGHT data
        los = ['los_stereo', 'los_sdo'] + add

        # ALL keys
        keys = fancy + los + pos

        # CHECK all
        for k1, v1 in choices.items():
            # CHECK key
            if k1 not in keys:
                raise ValueError(
                    f"Choices argument {k1} not recognized.\n"
                    f"Valid choices are ['{'\', \''.join(keys)}']."
                )

            # COMPLEX case
            if k1 in fancy:
                # CHECK value
                if not isinstance(v1, dict):
                    raise ValueError(
                        f"Choices argument {k1} must be a dictionary.\n"
                        f"Valid keys are ['{'\', \''.join(fancy_keys)}']."
                    )

                for i, v2 in enumerate(v1.values()):
                    if not isinstance(v2, fancy_types[i]):
                        raise ValueError(
                            f"Choices argument {k1} value {v2} must be a type {fancy_types[i]}\.\n"
                        )

            # POV case
            if k1 in pos:
                # CHECK value
                if v1 not in satellites:
                    raise ValueError(f"Choices argument {k1} must be {satellites}.")

            # LOS case
            if k1 in los:
                # CHECK value
                if not isinstance(v1, bool):
                    raise ValueError(f"Choices argument {k1} must be a boolean.")

        # SAVE
        formatted = Choices(choices=choices)
        return formatted
