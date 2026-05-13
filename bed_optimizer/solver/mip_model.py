from typing import List, Dict, Tuple
from dataclasses import dataclass
import numpy as np


@dataclass
class MIPModel:
    """Mixed Integer Programming model for bed allocation.

    Variables:
        x[p,b] = 1 if patient p is assigned to bed b, 0 otherwise
    """

    patients: List[str]  # patient IDs
    beds: List[str]  # bed IDs
    bed_to_ward: Dict[str, str]
    bed_to_dept: Dict[str, str]
    bed_to_gender: Dict[str, str]
    dept_beds: Dict[str, List[str]]  # dept -> list of beds

    def __post_init__(self):
        self.n_patients = len(self.patients)
        self.n_beds = len(self.beds)
        self.patient_idx = {p: i for i, p in enumerate(self.patients)}
        self.bed_idx = {b: i for i, b in enumerate(self.beds)}

    def build_constraint_matrix(self) -> np.ndarray:
        """Build compatibility matrix: 1 if patient can be assigned to bed."""
        matrix = np.zeros((self.n_patients, self.n_beds), dtype=int)

        for p_idx, patient_id in enumerate(self.patients):
            for b_idx, bed_id in enumerate(self.beds):
                # Patients can only be assigned to beds in same department
                if self.bed_to_dept.get(bed_id) == self._get_patient_dept(patient_id):
                    matrix[p_idx, b_idx] = 1

        return matrix

    def _get_patient_dept(self, patient_id: str) -> str:
        # This is a simplified version; in real impl would look up patient data
        return "UNKNOWN"

    def get_available_beds(self) -> List[str]:
        """Return list of bed IDs that are available for assignment."""
        return [b for b in self.beds if not self._is_bed_occupied(b)]

    def _is_bed_occupied(self, bed_id: str) -> bool:
        # Placeholder - would check actual bed status
        return False