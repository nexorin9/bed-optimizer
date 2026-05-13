"""Bed model for hospital bed management."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum


class BedStatus(Enum):
    VACANT = "vacant"       # 空床
    OCCUPIED = "occupied"   # 占用
    LOCKED = "locked"       # 锁定


@dataclass
class Bed:
    """Represents a hospital bed."""
    bed_id: str                           # 床位号，如 "A-001"
    ward: str                             # 病区名称，如 "内科一病区"
    dept: str                             # 所属科室，如 "心内科"
    status: BedStatus = BedStatus.VACANT  # 床位状态
    patient_id: Optional[str] = None      # 当前患者ID（占用时）
    gender: Optional[str] = None         # 患者性别（占用时）
    emergency_level: Optional[int] = None # 患者急诊级别（1=极急,2=急,3=普通）
    admitted_at: Optional[datetime] = None # 入院时间（占用时）
    locked_reason: Optional[str] = None  # 锁定原因

    def to_dict(self) -> dict:
        return {
            "bed_id": self.bed_id,
            "ward": self.ward,
            "dept": self.dept,
            "status": self.status.value,
            "patient_id": self.patient_id,
            "gender": self.gender,
            "emergency_level": self.emergency_level,
            "admitted_at": self.admitted_at.isoformat() if self.admitted_at else None,
            "locked_reason": self.locked_reason,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Bed":
        status = BedStatus(data.get("status", "vacant"))
        admitted_at = data.get("admitted_at")
        if admitted_at and isinstance(admitted_at, str):
            admitted_at = datetime.fromisoformat(admitted_at)
        return cls(
            bed_id=data["bed_id"],
            ward=data["ward"],
            dept=data["dept"],
            status=status,
            patient_id=data.get("patient_id"),
            gender=data.get("gender"),
            emergency_level=data.get("emergency_level"),
            admitted_at=admitted_at,
            locked_reason=data.get("locked_reason"),
        )

    def is_locked(self) -> bool:
        return self.status == BedStatus.LOCKED

    def is_occupied(self) -> bool:
        return self.status == BedStatus.OCCUPIED

    def is_vacant(self) -> bool:
        return self.status == BedStatus.VACANT