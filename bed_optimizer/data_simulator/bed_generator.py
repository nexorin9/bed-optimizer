"""Bed generator for creating hospital bed layout."""
import random
from typing import List, Dict
from bed_optimizer.models.bed import Bed, BedStatus


class BedGenerator:
    """生成医院床位静态数据."""

    WARDS = [
        ("内科一病区", "心内科"),
        ("内科二病区", "消化内科"),
        ("内科三病区", "呼吸内科"),
        ("外科一病区", "普外科"),
        ("外科二病区", "骨科"),
        ("外科三病区", "神经外科"),
        ("儿科病区", "儿科"),
        ("妇产科病区", "妇产科"),
        ("ICU病区", "重症医学科"),
        ("急诊病区", "急诊科"),
    ]

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)

    def generate_beds(self) -> List[Bed]:
        """生成全部床位数据."""
        beds = []
        bed_counter = 1

        for ward_name, dept in self.WARDS:
            # 每个病区 20-40 张床位
            num_beds = self.rng.randint(20, 40)

            for i in range(num_beds):
                bed_id = f"B{bed_counter:04d}"
                beds.append(Bed(
                    bed_id=bed_id,
                    ward=ward_name,
                    dept=dept,
                    status=BedStatus.VACANT,
                ))
                bed_counter += 1

        return beds

    def generate_beds_dict(self) -> Dict[str, Bed]:
        """生成床位字典 {bed_id: Bed}."""
        beds = self.generate_beds()
        return {bed.bed_id: bed for bed in beds}