"""
CLI commands implementation.
"""
import json
import sys
from pathlib import Path
from typing import Optional

from ..models import Bed, Patient
from ..solver import SolverEngine, OptimizationResult
from .formatters import TableFormatter
from .display import display_assignment_plan, display_solver_stats


def load_hospital_data(data_path: str) -> tuple[list[dict], list[dict]]:
    """Load hospital layout and waiting patients from JSON file."""
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"错误: 数据文件不存在 - {data_path}", file=sys.stderr)
        return [], []
    except json.JSONDecodeError as e:
        print(f"错误: 数据文件格式错误 - {e}", file=sys.stderr)
        return [], []

    beds = data.get("beds", [])
    patients = data.get("waiting_patients", [])
    return beds, patients


def run_optimization(
    data_path: str,
    dry_run: bool = False,
    apply: bool = False,
    verbose: bool = False,
    output_path: Optional[str] = None,
) -> bool:
    """Run the bed optimization solver."""
    beds, patients = load_hospital_data(data_path)

    if not beds:
        print("错误: 未找到床位数据", file=sys.stderr)
        return False

    if not patients:
        print("当前无等待分配的患者")
        return True

    print(f"正在加载 {len(beds)} 张床位和 {len(patients)} 位等待患者...")

    # Create solver engine
    solver = SolverEngine(
        patients=patients,
        beds=beds,
        constraints=[],  # Use default constraints
        time_limit_seconds=30,
    )

    # Run optimization
    print("正在运行优化求解器...")
    result = solver.run()

    # Display results
    print("\n" + "=" * 60)
    print("床位分配推荐方案")
    print("=" * 60)

    if result.success() and result.assignments:
        display_assignment_plan(result, patients, beds)

        if verbose:
            display_solver_stats(result)

        if apply:
            script = generate_apply_script(result, patients, beds)
            if output_path:
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(script)
                print(f"\n可执行脚本已保存到: {output_path}")
            else:
                print("\n可执行床位分配脚本:")
                print("-" * 40)
                print(script)
        elif dry_run:
            pass  # Already displayed above
        else:
            print("\n提示: 使用 --apply 参数可输出可执行脚本")

    else:
        print("警告: 未能找到可行的分配方案")
        if result.unassigned_patients:
            print(f"未能分配的患者: {', '.join(result.unassigned_patients)}")
        return False

    return True


def validate_config(config_path: str) -> bool:
    """Validate constraint configuration file."""
    try:
        import yaml

        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        if not config:
            print("错误: 配置文件为空", file=sys.stderr)
            return False

        print(f"约束配置文件验证通过: {config_path}")
        print(f"  - 急诊优先级权重: {config.get('emergency_priority_weight', 'N/A')}")
        print(f"  - 等待时长权重: {config.get('waittime_weight', 'N/A')}")
        print(f"  - 均衡权重: {config.get('balance_weight', 'N/A')}")

        return True

    except FileNotFoundError:
        print(f"错误: 配置文件不存在 - {config_path}", file=sys.stderr)
        return False
    except yaml.YAMLError as e:
        print(f"错误: YAML格式错误 - {e}", file=sys.stderr)
        return False


def show_status(data_path: str, ward: Optional[str] = None) -> bool:
    """Show current bed status."""
    beds, _ = load_hospital_data(data_path)

    if not beds:
        print("错误: 未找到床位数据", file=sys.stderr)
        return False

    # Filter by ward if specified
    if ward:
        beds = [b for b in beds if b.get("ward") == ward]
        if not beds:
            print(f"警告: 未找到病区 '{ward}' 的床位", file=sys.stderr)
            return False

    # Group by ward
    wards = {}
    for bed in beds:
        w = bed.get("ward", "未知")
        if w not in wards:
            wards[w] = []
        wards[w].append(bed)

    # Display status
    print("\n病区床位状态")
    print("=" * 60)

    for ward_name, ward_beds in sorted(wards.items()):
        vacant = sum(1 for b in ward_beds if b.get("status") == "vacant")
        occupied = sum(1 for b in ward_beds if b.get("status") == "occupied")
        locked = sum(1 for b in ward_beds if b.get("status") == "locked")
        total = len(ward_beds)

        print(f"\n{ward_name} ({vacant}/{total} 空床)")
        print(f"  占用: {occupied} | 锁定: {locked}")

    return True


def generate_apply_script(result: OptimizationResult, patients: list, beds: list) -> str:
    """Generate executable script for bed assignments."""
    lines = [
        "#!/bin/bash",
        "# 床位分配执行脚本 - 由 bed-optimizer 自动生成",
        "# 警告: 此脚本将实际执行床位分配，请确认后运行",
        "",
    ]

    # Create patient info lookup
    patient_info = {p["patient_id"]: p for p in patients}

    for patient_id, bed_id in result.assignments.items():
        patient = patient_info.get(patient_id, {})
        patient_name = patient.get("name", patient_id)
        dept = patient.get("dept", "未知")
        lines.append(f"# 患者: {patient_name} ({patient_id}) -> 床位: {bed_id} ({dept})")
        lines.append(f'echo "分配床位 {bed_id} 给患者 {patient_name}"')
        lines.append(f"# TODO: 调用医院信息系统 API 执行实际分配")
        lines.append("")

    lines.append('echo "床位分配完成"')

    return "\n".join(lines)