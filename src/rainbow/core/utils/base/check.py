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
    from rainbow.typing import VisTypes, ChoicesDict, IntegrationDict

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
        fancy_keys = ['full', 'integration']
        integration_keys = ['hours', 'voxel', 'fit']
        integration_types: list[type] = [int, bool, list]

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

                # DICT check
                for k2, v2 in v1.items():
                    # KEY check
                    if k2 not in fancy_keys:
                        raise ValueError(
                            f"Choices argument {k1} value {k2} not recognized.\n"
                            f"Valid keys are ['{'\', \''.join(fancy_keys)}']."
                        )

                    # TYPE check
                    if not isinstance(v2, (list, dict)):
                        raise ValueError(
                            f"Choices argument {k1} value {v2} must be a list or dictionary.\n"
                        )

                    # VALUE CHECK
                    if k2 == 'full':
                        Check._choice_integration(v2, integration_keys, integration_types)
                    else:
                        for item in v2:
                            Check._choice_integration(item, integration_keys, integration_types)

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

    @staticmethod
    def _choice_integration(choice: IntegrationDict, keys: list[str], types: list[type]) -> None:
        """
        Checks the validity of the choices when setting choices for data that contains integration
        values and fit values (c.f. IntegrationDict)

        Arguments:
            choice -- IntegrationDict
                The choices dict to check.
            keys -- list[str]
                The valid keys for the choices dict.
            types -- list[type]
                The valid types for the choices dict.

        Raises:
            ValueError: If any choice is invalid.
        """

        # TYPE check
        if not isinstance(choice, dict):
            raise ValueError(
                f"Choices argument {choice} must be a dictionary.\n"
                f"Valid keys are ['{'\', \''.join(keys)}']."
            )

        # KEY check
        for i, (k, v) in enumerate(choice.items()):
            # KEY check
            if k not in keys:
                raise ValueError(
                    f"Choices argument {choice} value {k} not recognized.\n"
                    f"Valid keys are ['{'\', \''.join(keys)}']."
                )

            # TYPE check
            if not isinstance(v, types[i]):
                raise ValueError(
                    f"Choices argument {choice} value {k} must be {types[i]}\n"
                )
