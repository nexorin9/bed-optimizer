"""YAML configuration schema and validation."""
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class ConstraintConfig(BaseModel):
    """Single constraint configuration."""
    name: str
    enabled: bool = True
    weight: float = 1.0
    params: Dict = Field(default_factory=dict)


class EmergencyLevelConfig(BaseModel):
    """Emergency level definition."""
    level: int
    name: str
    priority: int


class WardConfig(BaseModel):
    """Ward/病区 configuration."""
    ward_id: str
    name: str
    dept: str
    total_beds: int
    quota: Optional[int] = None  # 科室配额，如不填则等于total_beds


class HospitalConfig(BaseModel):
    """Main configuration schema for hospital bed optimization."""
    hospital_name: str = "示例医院"
    wards: List[WardConfig] = Field(default_factory=list)
    emergency_levels: List[EmergencyLevelConfig] = Field(default_factory=list)
    constraints: List[ConstraintConfig] = Field(default_factory=list)

    # Optimization weights
    waittime_weight: float = 1.0
    balance_weight: float = 0.5

    # Hard constraints enabled by default
    emergency_priority_enabled: bool = True
    dept_quota_enabled: bool = True
    gender_separation_enabled: bool = True

    class Config:
        extra = "allow"


def validate_config(config_data: dict) -> HospitalConfig:
    """Validate and parse configuration data."""
    return HospitalConfig(**config_data)


def load_yaml_config(yaml_path: str) -> HospitalConfig:
    """Load and validate YAML configuration file."""
    import yaml
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return validate_config(data)