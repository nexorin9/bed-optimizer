"""Emergency priority constraint -急诊患者优先分配."""
from bed_optimizer.rules.constraints import HardConstraint


class EmergencyPriorityConstraint(HardConstraint):
    """硬约束：急诊患者（级别1或2）必须优先分配床位.

    评估方式：急诊患者等待时长越长，违反约束程度越高。
    """

    def __init__(self, weight: float = 10.0):
        super().__init__("emergency_priority", weight)

    def evaluate(
        self,
        assignment: dict,
        beds: dict,
        patients: dict,
    ) -> float:
        """计算急诊患者等待时长加权总和."""
        total_cost = 0.0
        for patient_id, bed_id in assignment.items():
            patient = patients.get(patient_id)
            if not patient:
                continue
            # 急诊级别1或2
            if patient.emergency_level in (1, 2):
                # 等待时长越长，违反程度越高（指数增长）
                wait = patient.wait_time_hours
                cost = wait * self.weight * (2 if patient.emergency_level == 1 else 1)
                total_cost += cost
        return total_cost

    def is_hard(self) -> bool:
        return True