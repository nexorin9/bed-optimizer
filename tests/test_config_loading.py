"""测试配置文件加载"""
import pytest
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from bed_optimizer.config import (
    load_config,
    load_hospital_wards,
    load_emergency_levels,
    load_all_config,
    get_config_path
)


def test_get_config_path():
    """测试配置路径获取"""
    config_path = get_config_path()
    assert config_path.exists(), "配置目录应该存在"
    assert "config" in str(config_path), "路径应该包含 config"


def test_load_default_constraints():
    """测试加载默认约束配置"""
    config = load_config()
    assert config is not None, "配置不应为空"
    assert "hard_constraints" in config, "配置应包含硬约束"
    assert "soft_constraints" in config, "配置应包含软约束"
    assert "optimization" in config, "配置应包含优化参数"


def test_load_hospital_wards():
    """测试加载病区配置"""
    wards = load_hospital_wards()
    assert wards is not None, "病区配置不应为空"
    assert "wards" in wards, "应包含 wards 键"
    assert len(wards["wards"]) == 10, "应有10个病区"

    # 检查病区结构
    first_ward = wards["wards"][0]
    assert "ward_id" in first_ward
    assert "name" in first_ward
    assert "total_beds" in first_ward
    assert "quota" in first_ward


def test_load_emergency_levels():
    """测试加载急诊级别配置"""
    levels = load_emergency_levels()
    assert levels is not None, "急诊级别配置不应为空"
    assert "emergency_levels" in levels, "应包含 emergency_levels 键"
    assert len(levels["emergency_levels"]) == 3, "应有3个急诊级别"

    # 检查急诊级别结构
    for level in levels["emergency_levels"]:
        assert "level" in level
        assert "name" in level
        assert "priority_weight" in level


def test_load_all_config():
    """测试加载所有配置"""
    all_config = load_all_config()
    assert "constraints" in all_config
    assert "wards" in all_config
    assert "emergency_levels" in all_config


def test_hard_constraints_structure():
    """测试硬约束结构"""
    config = load_config()
    hard = config["hard_constraints"]

    # 急诊优先级
    assert "emergency_priority" in hard
    ep = hard["emergency_priority"]
    assert ep["enabled"] is True
    assert len(ep["levels"]) == 3

    # 科室配额
    assert "dept_quota" in hard
    assert "gender_separation" in hard


def test_soft_constraints_structure():
    """测试软约束结构"""
    config = load_config()
    soft = config["soft_constraints"]

    assert "waittime_optimization" in soft
    assert "load_balancing" in soft

    # 检查等待时间优化配置
    wt = soft["waittime_optimization"]
    assert "weight" in wt
    assert "penalty_per_hour" in wt

    # 检查负载均衡配置
    lb = soft["load_balancing"]
    assert "weight" in lb
    assert "target_occupancy" in lb


def test_optimization_params():
    """测试优化参数"""
    config = load_config()
    opt = config["optimization"]

    assert "time_limit_seconds" in opt
    assert opt["time_limit_seconds"] == 30
    assert "population_size" in opt
    assert "max_iterations" in opt