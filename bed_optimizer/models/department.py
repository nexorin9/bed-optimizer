"""Department model for hospital departments/wards."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Department:
    """Represents a hospital department/ward."""
    dept_id: str                           # 科室ID
    name: str                              # 科室名称
    quota: int                             # 床位配额
    occupied: int = 0                      # 已占用床位数
    emergency_beds: int = 0                # 急诊预留床位数

    def to_dict(self) -> dict:
        return {
            "dept_id": self.dept_id,
            "name": self.name,
            "quota": self.quota,
            "occupied": self.occupied,
            "emergency_beds": self.emergency_beds,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Department":
        return cls(
            dept_id=data["dept_id"],
            name=data["name"],
            quota=data["quota"],
            occupied=data.get("occupied", 0),
            emergency_beds=data.get("emergency_beds", 0),
        )

    def available_beds(self) -> int:
        """可用床位数（配额 - 已占用 - 急诊预留）"""
        return max(0, self.quota - self.occupied - self.emergency_beds)

    def occupancy_rate(self) -> float:
        """占用率"""
        if self.quota == 0:
            return 0.0
        return self.occupied / self.quota