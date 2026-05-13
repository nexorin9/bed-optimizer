"""Wait time optimization constraint -等待时长最小化."""
from bed_optimizer.rules.constraints import SoftConstraint


class WaitTimeOptimization(SoftConstraint):
    """软约束：最小化所有患者的等待时长.

    评估方式：等待时长越长，成本越高。
    """

    def __init__(self, weight: float = 1.0):
        super().__init__("waittime_optimization", weight)

    def evaluate(
        self,
        assignment: dict,
        beds: dict,
        patients: dict,
    ) -> float:
        """计算等待时长加权总和."""
        total_cost = 0.0
        for patient_id, bed_id in assignment.items():
            patient = patients.get(patient_id)
            if not patient:
                continue
            total_cost += patient.wait_time_hours * self.weight
        return total_cost

    def is_hard(self) -> bool:
        return False