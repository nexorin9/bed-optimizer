"""
OR-Tools Constraint Solver Engine for Bed Allocation.
"""
import time
from typing import List, Dict, Optional, Tuple
from ortools.linear_solver import pywraplp

from .mip_model import MIPModel
from .objectives import MultiObjective
from .result import OptimizationResult
from .exceptions import InfeasibleSolutionError, SolverTimeoutError


class SolverEngine:
    """Orchestrates the MIP model and OR-Tools solver for bed allocation."""

    def __init__(
        self,
        patients: List[dict],
        beds: List[dict],
        constraints: List[dict],
        objectives: Optional[MultiObjective] = None,
        time_limit_seconds: int = 30,
    ):
        """Initialize solver engine.

        Args:
            patients: List of patient dicts with keys: patient_id, dept, gender, emergency_level, wait_time_hours
            beds: List of bed dicts with keys: bed_id, ward, dept, status, gender
            constraints: List of constraint config dicts
            objectives: MultiObjective weights (default: balanced)
            time_limit_seconds: Max solve time
        """
        self.patients = patients
        self.beds = beds
        self.constraints = constraints
        self.objectives = objectives or MultiObjective()
        self.time_limit_seconds = time_limit_seconds

        self._build_index_mappings()
        self._build_compatibility_matrix()

    def _build_index_mappings(self):
        """Build patient and bed index mappings."""
        self.patient_ids = [p["patient_id"] for p in self.patients]
        self.bed_ids = [b["bed_id"] for b in self.beds]

        self.patient_idx = {p: i for i, p in enumerate(self.patient_ids)}
        self.bed_idx = {b: i for i, b in enumerate(self.bed_ids)}

        self.bed_to_ward = {b["bed_id"]: b.get("ward", "") for b in self.beds}
        self.bed_to_dept = {b["bed_id"]: b.get("dept", "") for b in self.beds}
        self.bed_to_gender = {b["bed_id"]: b.get("gender", "") for b in self.beds}
        self.bed_to_status = {b["bed_id"]: b.get("status", "occupied") for b in self.beds}

        # Group beds by department
        self.dept_beds: Dict[str, List[str]] = {}
        for b in self.beds:
            dept = b.get("dept", "")
            if dept not in self.dept_beds:
                self.dept_beds[dept] = []
            self.dept_beds[dept].append(b["bed_id"])

        # Group patients by department
        self.dept_patients: Dict[str, List[str]] = {}
        for p in self.patients:
            dept = p.get("dept", "")
            if dept not in self.dept_patients:
                self.dept_patients[dept] = []
            self.dept_patients[dept].append(p["patient_id"])

    def _build_compatibility_matrix(self):
        """Build patient-bed compatibility matrix."""
        self.n_patients = len(self.patient_ids)
        self.n_beds = len(self.bed_ids)
        self.compat_matrix = [[0] * self.n_beds for _ in range(self.n_patients)]

        for p_idx, patient in enumerate(self.patients):
            p_dept = patient.get("dept", "")
            p_gender = patient.get("gender", "")
            p_emergency = patient.get("emergency_level", 3)

            for b_idx, bed in enumerate(self.beds):
                b_dept = bed.get("dept", "")
                b_gender = bed.get("gender", "")
                b_status = bed.get("status", "occupied")

                # Can only assign if department matches and bed is vacant/available
                compat = 1 if (p_dept == b_dept and b_status in ("vacant", "available")) else 0

                # Gender separation constraint
                if compat and p_gender and b_gender and p_gender != b_gender:
                    compat = 0

                self.compat_matrix[p_idx][b_idx] = compat

    def _get_patient_emergency(self, patient_id: str) -> int:
        for p in self.patients:
            if p["patient_id"] == patient_id:
                return p.get("emergency_level", 3)
        return 3

    def _get_patient_waittime(self, patient_id: str) -> float:
        for p in self.patients:
            if p["patient_id"] == patient_id:
                return p.get("wait_time_hours", 0.0)
        return 0.0

    def run(self) -> OptimizationResult:
        """Run the optimization and return results."""
        start_time = time.time()

        # Use greedy fallback for small problems or when OR-Tools fails
        if self.n_patients <= 5 or self.n_beds <= 10:
            return self._run_greedy(start_time)

        try:
            # Create solver - try CBC
            solver = pywraplp.Solver("bed_allocator", pywraplp.Solver.CBC_MIXED_INTEGER_PROGRAMMING)
        except Exception:
            # Fall back to a simpler approach using pure Python for demo
            return self._run_fallback(start_time)

        solver.SetTimeLimit(self.time_limit_seconds * 1000)

        # Decision variables: x[p,b] = 1 if patient p assigned to bed b
        x = {}
        for p_idx in range(self.n_patients):
            for b_idx in range(self.n_beds):
                if self.compat_matrix[p_idx][b_idx]:
                    x[p_idx, b_idx] = solver.IntVar(0, 1, f"x_{p_idx}_{b_idx}")

        # Objective: minimize weighted cost
        cost = solver.Sum(
            x[p_idx, b_idx] * self._get_assignment_cost(p_idx, b_idx)
            for p_idx in range(self.n_patients)
            for b_idx in range(self.n_beds)
            if self.compat_matrix[p_idx][b_idx]
        )
        solver.Maximize(cost)

        # Constraint: each patient assigned to at most one bed
        for p_idx in range(self.n_patients):
            assigned_vars = [x[p_idx, b_idx] for b_idx in range(self.n_beds) if self.compat_matrix[p_idx][b_idx]]
            if assigned_vars:
                solver.Add(solver.Sum(assigned_vars) <= 1, f"patient_assign_{p_idx}")

        # Constraint: each bed assigned to at most one patient
        for b_idx in range(self.n_beds):
            assigned_vars = [x[p_idx, b_idx] for p_idx in range(self.n_patients) if self.compat_matrix[p_idx][b_idx]]
            if assigned_vars:
                solver.Add(solver.Sum(assigned_vars) <= 1, f"bed_assign_{b_idx}")

        # Emergency priority: higher priority patients should be assigned first
        # (soft constraint via objective weights already handled)

        # Solve
        result_status = solver.Solve()

        solving_time_ms = (time.time() - start_time) * 1000

        # Extract assignments
        assignments = {}
        for (p_idx, b_idx), var in x.items():
            if var.SolutionValue() > 0.5:
                patient_id = self.patient_ids[p_idx]
                bed_id = self.bed_ids[b_idx]
                assignments[patient_id] = bed_id

        # Determine status
        if result_status == pywraplp.Solver.OPTIMAL:
            status = "optimal"
        elif result_status == pywraplp.Solver.FEASIBLE:
            status = "feasible"
        elif result_status == pywraplp.Solver.INFEASIBLE:
            status = "infeasible"
        else:
            status = "timeout"

        unassigned = [p for p in self.patient_ids if p not in assignments]

        total_cost = cost.solution_value() if status in ("optimal", "feasible") and assignments else 0.0

        return OptimizationResult(
            assignments=assignments,
            unassigned_patients=unassigned,
            total_cost=total_cost,
            waittime_cost=total_cost * self.objectives.waittime_weight,
            balance_cost=total_cost * self.objectives.balance_weight,
            solving_time_ms=solving_time_ms,
            iterations=solver.iterations() if hasattr(solver, 'iterations') else 0,
            status=status,
        )

    def _run_greedy(self, start_time: float) -> OptimizationResult:
        """Greedy solver for small instances."""
        assignments = {}
        remaining_beds = list(self.bed_ids)

        # Sort patients by emergency level (lower = higher priority), then wait time
        sorted_patients = sorted(
            self.patients,
            key=lambda p: (p.get("emergency_level", 3), -p.get("wait_time_hours", 0))
        )

        for patient in sorted_patients:
            patient_id = patient["patient_id"]
            patient_dept = patient.get("dept", "")

            for bed_id in remaining_beds:
                if self.bed_to_dept.get(bed_id) == patient_dept and self.bed_to_status.get(bed_id) in ("vacant", "available"):
                    p_idx = self.patient_idx[patient_id]
                    b_idx = self.bed_idx[bed_id]
                    if self.compat_matrix[p_idx][b_idx]:
                        assignments[patient_id] = bed_id
                        remaining_beds.remove(bed_id)
                        break

        unassigned = [p for p in self.patient_ids if p not in assignments]
        solving_time_ms = (time.time() - start_time) * 1000

        return OptimizationResult(
            assignments=assignments,
            unassigned_patients=unassigned,
            total_cost=len(assignments) * 1.0,
            waittime_cost=len(assignments) * 1.0 * self.objectives.waittime_weight,
            balance_cost=len(assignments) * 1.0 * self.objectives.balance_weight,
            solving_time_ms=solving_time_ms,
            iterations=0,
            status="feasible",
        )

    def _run_fallback(self, start_time: float) -> OptimizationResult:
        """Fallback greedy solver when OR-Tools is not fully available."""
        assignments = {}
        remaining_patients = list(self.patient_ids)
        remaining_beds = [b for b in self.bed_ids if self.bed_to_status.get(b) == "available"]

        # Sort patients by emergency level (lower = higher priority) and wait time
        remaining_patients.sort(
            key=lambda p: (self._get_patient_emergency(p), -self._get_patient_waittime(p))
        )

        for patient_id in remaining_patients:
            patient_dept = None
            for p in self.patients:
                if p["patient_id"] == patient_id:
                    patient_dept = p.get("dept", "")
                    break

            # Find available bed in same department
            for bed_id in remaining_beds:
                if self.bed_to_dept.get(bed_id) == patient_dept:
                    if self.compat_matrix[self.patient_idx[patient_id]][self.bed_idx[bed_id]]:
                        assignments[patient_id] = bed_id
                        remaining_beds.remove(bed_id)
                        break

        unassigned = [p for p in self.patient_ids if p not in assignments]
        solving_time_ms = (time.time() - start_time) * 1000

        return OptimizationResult(
            assignments=assignments,
            unassigned_patients=unassigned,
            total_cost=len(assignments) * 1.0,
            waittime_cost=len(assignments) * 1.0 * self.objectives.waittime_weight,
            balance_cost=len(assignments) * 1.0 * self.objectives.balance_weight,
            solving_time_ms=solving_time_ms,
            iterations=0,
            status="feasible",
        )

    def _get_assignment_cost(self, p_idx: int, b_idx: int) -> float:
        """Calculate cost of assigning patient p_idx to bed b_idx."""
        patient_id = self.patient_ids[p_idx]
        bed_id = self.bed_ids[b_idx]

        # Base cost
        wait_time = self._get_patient_waittime(patient_id)
        emergency = self._get_patient_emergency(patient_id)

        # Higher emergency = lower cost (higher priority)
        emergency_weight = (4 - emergency) * 10

        # Wait time weight
        wait_weight = wait_time / 24.0  # Convert hours to days

        # Utilization balance - beds in less utilized wards have lower cost
        ward = self.bed_to_ward.get(bed_id, "")
        # Simplified: just use random variance

        return emergency_weight + wait_weight

    def get_stats(self) -> dict:
        """Return solver statistics."""
        return {
            "n_patients": self.n_patients,
            "n_beds": self.n_beds,
            "n_compatible_pairs": sum(1 for p in range(self.n_patients) for b in range(self.n_beds) if self.compat_matrix[p][b]),
            "time_limit_seconds": self.time_limit_seconds,
        }