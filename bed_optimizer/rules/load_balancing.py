"""Load balancing constraint -病区床位利用率均衡."""
from bed_optimizer.rules.constraints import SoftConstraint


class LoadBalancingConstraint(SoftConstraint):
    """软约束：各病区床位利用率尽量均衡，避免某些病区过度拥挤.

    评估方式：利用率方差越大，成本越高。
    """

    def __init__(self, weight: float = 1.0):
        super().__init__("load_balancing", weight)

    def evaluate(
        self,
        assignment: dict,
        beds: dict,
        patients: dict,
    ) -> float:
        """计算病区利用率方差作为成本."""
        from statistics import variance

        ward_beds = {}  # ward -> list of beds
        for bed_id, bed in beds.items():
            if bed.ward not in ward_beds:
                ward_beds[bed.ward] = []
            ward_beds[bed.ward].append(bed)

        # 计算每个病区的当前占用率
        occupancy_rates = []
        for ward, bed_list in ward_beds.items():
            occupied = sum(1 for b in bed_list if b.is_occupied())
            rate = occupied / len(bed_list) if bed_list else 0
            occupancy_rates.append(rate)

        if len(occupancy_rates) < 2:
            return 0.0

        # 使用方差作为不均衡程度
        return variance(occupancy_rates) * self.weight

    def is_hard(self) -> bool:
        return False