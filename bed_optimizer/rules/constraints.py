"""Base constraint classes for bed assignment rules."""
from abc import ABC, abstractmethod
from typing import List, Tuple


class Constraint(ABC):
    """Base class for all constraints."""

    def __init__(self, name: str, weight: float = 1.0):
        self.name = name
        self.weight = weight

    @abstractmethod
    def evaluate(
        self,
        assignment: dict,  # patient_id -> bed_id
        beds: dict,        # bed_id -> bed
        patients: dict,    # patient_id -> patient
    ) -> float:
        """Evaluate constraint violation cost. Lower is better."""
        pass

    @abstractmethod
    def is_hard(self) -> bool:
        """Return True if this is a hard constraint (must not be violated)."""
        pass


class HardConstraint(Constraint):
    """Hard constraints that must be satisfied."""

    def is_hard(self) -> bool:
        return True


class SoftConstraint(Constraint):
    """Soft constraints that can be violated with a cost."""

    def is_hard(self) -> bool:
        return False