"""Patient model for waiting/admitted patients."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Patient:
    """Represents a patient waiting for bed assignment."""
    patient_id: str                    # 患者ID
    name: str                           # 姓名
    gender: str                        # 性别
    age: int                           # 年龄
    dept: str                          # 目标科室
    emergency_level: int = 3           # 急诊级别：1=极急, 2=急, 3=普通
    wait_time_hours: float = 0.0      # 等待时长（小时）
    diagnosis: Optional[str] = None    # 诊断

    def to_dict(self) -> dict:
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "gender": self.gender,
            "age": self.age,
            "dept": self.dept,
            "emergency_level": self.emergency_level,
            "wait_time_hours": self.wait_time_hours,
            "diagnosis": self.diagnosis,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Patient":
        return cls(
            patient_id=data["patient_id"],
            name=data["name"],
            gender=data["gender"],
            age=data["age"],
            dept=data["dept"],
            emergency_level=data.get("emergency_level", 3),
            wait_time_hours=data.get("wait_time_hours", 0.0),
            diagnosis=data.get("diagnosis"),
        )

    def is_emergency(self) -> bool:
        """判断是否为急诊患者（级别1或2）"""
        return self.emergency_level in (1, 2)