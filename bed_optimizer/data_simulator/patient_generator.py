"""Patient generator for creating waiting patients."""
import random
from typing import List, Dict
from bed_optimizer.models.patient import Patient


class PatientGenerator:
    """生成等待分配的模拟患者数据."""

    FIRST_NAMES_M = ["张", "王", "李", "刘", "陈", "杨", "赵", "黄", "周", "吴"]
    FIRST_NAMES_F = ["王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴"]
    LAST_NAMES = ["伟", "芳", "娜", "敏", "静", "丽", "强", "磊", "军", "洋"]

    DEPTS = [
        "心内科", "消化内科", "呼吸内科", "普外科", "骨科",
        "神经外科", "儿科", "妇产科", "重症医学科", "急诊科",
    ]

    DIAGNOSES = [
        "肺炎", "胃炎", "阑尾炎", "骨折", "高血压",
        "糖尿病", "冠心病", "脑梗死", "胆囊炎", "肾结石",
    ]

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)

    def _generate_name(self, gender: str) -> str:
        """生成随机姓名."""
        if gender == "M":
            first = self.rng.choice(self.FIRST_NAMES_M)
        else:
            first = self.rng.choice(self.FIRST_NAMES_F)
        last = self.rng.choice(self.LAST_NAMES)
        return f"{first}{last}"

    def generate_patients(self, num_patients: int = 20) -> List[Patient]:
        """生成等待分配的患者列表."""
        patients = []

        for i in range(num_patients):
            patient_id = f"P{i+1:04d}"
            gender = self.rng.choice(["M", "F"])
            name = self._generate_name(gender)
            age = self.rng.randint(18, 85)
            dept = self.rng.choice(self.DEPTS)

            # 急诊级别：80%普通(3)，15%急(2)，5%极急(1)
            level_rand = self.rng.random()
            if level_rand < 0.05:
                emergency_level = 1
            elif level_rand < 0.20:
                emergency_level = 2
            else:
                emergency_level = 3

            # 等待时长：0-48小时
            wait_time_hours = self.rng.uniform(0, 48)

            diagnosis = self.rng.choice(self.DIAGNOSES)

            patients.append(Patient(
                patient_id=patient_id,
                name=name,
                gender=gender,
                age=age,
                dept=dept,
                emergency_level=emergency_level,
                wait_time_hours=round(wait_time_hours, 1),
                diagnosis=diagnosis,
            ))

        return patients

    def generate_patients_dict(self, num_patients: int = 20) -> Dict[str, Patient]:
        """生成患者字典 {patient_id: Patient}."""
        patients = self.generate_patients(num_patients)
        return {p.patient_id: p for p in patients}