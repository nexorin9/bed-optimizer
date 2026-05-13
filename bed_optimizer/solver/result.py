from dataclasses import dataclass
from typing import Optional


@dataclass
class OptimizationResult:
    """Result of a bed allocation optimization run."""

    assignments: dict  # patient_id -> bed_id
    unassigned_patients: list  # patient_ids that couldn't be assigned
    total_cost: float
    waittime_cost: float
    balance_cost: float
    solving_time_ms: float
    iterations: int
    status: str  # "optimal", "feasible", "infeasible", "timeout"

    def success(self) -> bool:
        return self.status in ("optimal", "feasible")

    def summary(self) -> str:
        assigned = len(self.assignments)
        unassigned = len(self.unassigned_patients)
        return (
            f"Status: {self.status} | "
            f"Assigned: {assigned} | "
            f"Unassigned: {unassigned} | "
            f"Cost: {self.total_cost:.4f} | "
            f"Time: {self.solving_time_ms:.1f}ms"
        )


@dataclass
class AssignmentDetail:
    """Detailed information about a single assignment."""

    patient_id: str
    bed_id: str
    ward: str
    dept: str
    gender: str
    emergency_level: int
    wait_time_hours: float
    is_new: bool  # True if this is a new recommendation vs existing