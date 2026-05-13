"""
Display utilities for CLI output with colors and formatting.
"""
import sys
from typing import Optional

# ANSI color codes
class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


def colored(text: str, color: str) -> str:
    """Apply color to text if output is a terminal."""
    if sys.stdout.isatty():
        return f"{color}{text}{Colors.RESET}"
    return text


def display_assignment_plan(result, patients: list, beds: list):
    """Display the assignment plan with formatting."""
    if not result.assignments:
        print(colored("未找到可行的分配方案", Colors.YELLOW))
        return

    # Create lookup maps
    patient_map = {p["patient_id"]: p for p in patients}
    bed_map = {b["bed_id"]: b for b in beds}

    # Group assignments by ward
    ward_assignments = {}
    for patient_id, bed_id in result.assignments.items():
        bed = bed_map.get(bed_id, {})
        ward = bed.get("ward", "未知")
        if ward not in ward_assignments:
            ward_assignments[ward] = []
        ward_assignments[ward].append((patient_id, bed_id))

    print()
    assigned_count = len(result.assignments)
    unassigned_count = len(result.unassigned_patients)

    print(colored(f"已分配: {assigned_count} 位患者", Colors.GREEN))
    if unassigned_count > 0:
        print(colored(f"未分配: {unassigned_count} 位患者 ({', '.join(result.unassigned_patients)})", Colors.YELLOW))

    print()

    for ward, assignments in sorted(ward_assignments.items()):
        print(colored(f"【{ward}】", Colors.BOLD + Colors.CYAN))
        print("-" * 50)

        for patient_id, bed_id in sorted(assignments):
            patient = patient_map.get(patient_id, {})
            emergency = patient.get("emergency_level", 3)
            wait_time = patient.get("wait_time_hours", 0)

            # Color by emergency level
            if emergency == 1:
                emergency_color = Colors.RED
                emergency_text = "极急"
            elif emergency == 2:
                emergency_color = Colors.YELLOW
                emergency_text = "急"
            else:
                emergency_color = Colors.GREEN
                emergency_text = "普通"

            print(
                f"  {colored(patient_id, Colors.BOLD)} "
                f"({patient.get('name', '未知')}) -> "
                f"{colored(bed_id, Colors.CYAN)} "
                f"急诊: {colored(emergency_text, emergency_color)} "
                f"等待: {colored(f'{wait_time:.1f}h', Colors.DIM)}"
            )
        print()


def display_solver_stats(result):
    """Display solver statistics."""
    print()
    print(colored("求解器统计", Colors.BOLD + Colors.HEADER))
    print("-" * 40)
    print(f"  状态: {result.status}")
    print(f"  耗时: {result.solving_time_ms:.1f} ms")
    print(f"  迭代次数: {result.iterations}")
    print(f"  总成本: {result.total_cost:.4f}")

    if result.waittime_cost > 0:
        print(f"  等待成本: {result.waittime_cost:.4f}")
    if result.balance_cost > 0:
        print(f"  均衡成本: {result.balance_cost:.4f}")
    print()


def display_unassigned_patients(unassigned: list, patients: list):
    """Display unassigned patients with warning."""
    if not unassigned:
        return

    print(colored("\n警告: 以下患者未能分配到床位", Colors.YELLOW))
    print("-" * 40)

    patient_map = {p["patient_id"]: p for p in patients}

    for patient_id in unassigned:
        patient = patient_map.get(patient_id, {})
        print(
            f"  {colored(patient_id, Colors.RED)} "
            f"科室: {patient.get('dept', '未知')} "
            f"急诊: {patient.get('emergency_level', '-')}级 "
            f"等待: {patient.get('wait_time_hours', 0):.1f}h"
        )


def print_success(message: str):
    """Print success message."""
    print(colored(f"✓ {message}", Colors.GREEN))


def print_error(message: str):
    """Print error message."""
    print(colored(f"✗ {message}", Colors.RED))


def print_warning(message: str):
    """Print warning message."""
    print(colored(f"⚠ {message}", Colors.YELLOW))


def print_info(message: str):
    """Print info message."""
    print(colored(f"ℹ {message}", Colors.BLUE))