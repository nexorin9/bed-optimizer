"""Occupancy generator for simulating current bed occupancy."""
import random
from typing import List, Dict
from bed_optimizer.models.bed import Bed, BedStatus
from bed_optimizer.data_simulator.bed_generator import BedGenerator
from bed_optimizer.data_simulator.patient_generator import PatientGenerator


class OccupancyGenerator:
    """生成当前床位占用状态（70-90%占用率）."""

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)
        self.bed_gen = BedGenerator(seed=seed)
        self.patient_gen = PatientGenerator(seed=seed)

    def generate_occupancy(
        self,
        beds: List[Bed] = None,
        occupancy_rate: float = None,
    ) -> List[Bed]:
        """根据占用率生成床位占用状态.

        Args:
            beds: 床位列表（若为None则自动生成）
            occupancy_rate: 目标占用率（0.7-0.9之间随机）

        Returns:
            更新后的床位列表（带占用状态）
        """
        if beds is None:
            beds = self.bed_gen.generate_beds()

        if occupancy_rate is None:
            occupancy_rate = self.rng.uniform(0.7, 0.9)

        # 计算应占用床位数
        total_beds = len(beds)
        occupied_count = int(total_beds * occupancy_rate)

        # 生成已占用的患者（用于填充已占用床位）
        existing_patients = self.patient_gen.generate_patients(num_patients=occupied_count)

        # 随机选择要占用的床位（使用患者索引作为映射）
        bed_indices = list(range(total_beds))
        self.rng.shuffle(bed_indices)

        # 更新床位状态：取前occupied_count个床位
        for i in range(min(occupied_count, len(bed_indices))):
            bed_idx = bed_indices[i]
            patient = existing_patients[i]
            bed = beds[bed_idx]
            bed.status = BedStatus.OCCUPIED
            bed.patient_id = patient.patient_id
            bed.gender = patient.gender
            bed.emergency_level = patient.emergency_level
            bed.admitted_at = self.rng.choice([None])

        return beds

    def generate_occupancy_with_patients(
        self,
        beds: List[Bed],
        patients: List,  # Patient list
        occupancy_rate: float = None,
    ) -> List[Bed]:
        """使用已有患者列表生成占用状态.

        Args:
            beds: 床位列表
            patients: 患者列表（需足够覆盖占用床位）
            occupancy_rate: 目标占用率

        Returns:
            更新后的床位列表
        """
        if occupancy_rate is None:
            occupancy_rate = self.rng.uniform(0.7, 0.9)

        total_beds = len(beds)
        occupied_count = min(int(total_beds * occupancy_rate), len(patients))

        # 随机选择要占用的床位
        bed_indices = list(range(total_beds))
        self.rng.shuffle(bed_indices)

        # 使用前 occupied_count 个随机选择的床位
        for i in range(occupied_count):
            bed_idx = bed_indices[i]
            patient = patients[i]
            bed = beds[bed_idx]
            bed.status = BedStatus.OCCUPIED
            bed.patient_id = patient.patient_id
            bed.gender = patient.gender
            bed.emergency_level = patient.emergency_level

        return beds