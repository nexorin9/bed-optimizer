"""Gender separation constraint -男女床位分离."""
from bed_optimizer.rules.constraints import HardConstraint


class GenderSeparationConstraint(HardConstraint):
    """硬约束：男女患者不得分配到同一病区相邻床位（或指定混合区域）.

    评估方式：如果男女混用同一病区，违反约束。
    """

    def __init__(self, weight: float = 100.0):
        super().__init__("gender_separation", weight)

    def evaluate(
        self,
        assignment: dict,
        beds: dict,
        patients: dict,
    ) -> float:
        """计算男女混区程度."""
        total_cost = 0.0
        ward_genders = {}  # ward -> set of genders

        for patient_id, bed_id in assignment.items():
            patient = patients.get(patient_id)
            bed = beds.get(bed_id)
            if not patient or not bed:
                continue

            if bed.ward not in ward_genders:
                ward_genders[bed.ward] = set()
            ward_genders[bed.ward].add(patient.gender)

        # 每个病区超过1种性别就要扣分
        for ward, genders in ward_genders.items():
            if len(genders) > 1:
                total_cost += self.weight * len(genders)

        return total_cost

    def is_hard(self) -> bool:
        return True