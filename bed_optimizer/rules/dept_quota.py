"""Department quota constraint -科室床位配额不可超."""
from bed_optimizer.rules.constraints import HardConstraint


class DeptQuotaConstraint(HardConstraint):
    """硬约束：每个科室占用的床位数不得超过其配额.

    评估方式：超出配额越多，违反约束程度越高。
    """

    def __init__(self, weight: float = 100.0):
        super().__init__("dept_quota", weight)

    def evaluate(
        self,
        assignment: dict,
        beds: dict,
        patients: dict,
    ) -> float:
        """计算科室配额超出程度."""
        # 统计每个科室当前分配床位数
        dept_used = {}
        for patient_id, bed_id in assignment.items():
            patient = patients.get(patient_id)
            bed = beds.get(bed_id)
            if not patient or not bed:
                continue
            dept = patient.dept
            if dept not in dept_used:
                dept_used[dept] = 0
            dept_used[dept] += 1

        # 计算超出配额的成本
        total_cost = 0.0
        for dept, used in dept_used.items():
            # 这里需要从外部传入科室配额信息
            # 暂时返回0，实际使用时会通过配置传入
            pass
        return total_cost

    def is_hard(self) -> bool:
        return True