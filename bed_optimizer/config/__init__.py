"""床位优化器配置模块"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any


def get_config_path() -> Path:
    """获取配置目录路径"""
    # 获取当前模块所在目录
    current_dir = Path(__file__).parent
    # 配置目录在 bed_optimizer/config/（与 bed_optimizer 同级）
    config_dir = current_dir.parent.parent / "config"
    return config_dir


def load_yaml(filename: str) -> Dict[str, Any]:
    """加载单个 YAML 配置文件"""
    config_path = get_config_path() / filename
    if not config_path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_config(config_name: str = "default_constraints.yaml") -> Dict[str, Any]:
    """加载指定名称的配置文件

    Args:
        config_name: 配置文件名，默认加载默认约束配置

    Returns:
        配置字典
    """
    return load_yaml(config_name)


def load_hospital_wards() -> Dict[str, Any]:
    """加载医院病区配置"""
    return load_yaml("hospital_wards.yaml")


def load_emergency_levels() -> Dict[str, Any]:
    """加载急诊级别配置"""
    return load_yaml("emergency_levels.yaml")


def load_all_config() -> Dict[str, Dict[str, Any]]:
    """加载所有配置

    Returns:
        包含所有配置的字典
    """
    return {
        "constraints": load_config(),
        "wards": load_hospital_wards(),
        "emergency_levels": load_emergency_levels()
    }


__all__ = [
    "load_config",
    "load_hospital_wards",
    "load_emergency_levels",
    "load_all_config",
    "get_config_path"
]