"""
Bed Optimizer CLI - Main entry point for the bed allocation optimization tool.
"""
import argparse
import sys
from typing import Optional

from .commands import run_optimization, validate_config, show_status


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="bed-optimizer",
        description="住院床位实时智能调度系统 - 基于多目标优化算法的床位分配推荐工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # run command - main optimization
    run_parser = subparsers.add_parser("run", help="运行床位优化求解器")
    run_parser.add_argument(
        "--data",
        type=str,
        default="data/hospital_layout.json",
        help="床位数据文件路径（默认: data/hospital_layout.json）",
    )
    run_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅显示推荐方案，不输出可执行脚本",
    )
    run_parser.add_argument(
        "--apply",
        action="store_true",
        help="输出可执行的床位分配脚本",
    )
    run_parser.add_argument(
        "--verbose",
        action="store_true",
        help="显示求解统计信息（迭代次数、目标函数值等）",
    )
    run_parser.add_argument(
        "--output",
        type=str,
        help="指定输出文件路径（默认输出到stdout）",
    )

    # validate-config command
    validate_parser = subparsers.add_parser("validate-config", help="验证约束配置文件")
    validate_parser.add_argument(
        "--config",
        type=str,
        default="config/default_constraints.yaml",
        help="约束配置文件路径",
    )

    # show-status command
    status_parser = subparsers.add_parser("show-status", help="显示当前床位状态")
    status_parser.add_argument(
        "--data",
        type=str,
        default="data/hospital_layout.json",
        help="床位数据文件路径",
    )
    status_parser.add_argument(
        "--ward",
        type=str,
        help="指定病区名称（不指定则显示所有）",
    )

    return parser


def main(args: Optional[list] = None) -> int:
    """Main CLI entry point."""
    parser = create_parser()
    parsed = parser.parse_args(args)

    if parsed.command is None:
        parser.print_help()
        return 0

    try:
        if parsed.command == "run":
            success = run_optimization(
                data_path=parsed.data,
                dry_run=parsed.dry_run,
                apply=parsed.apply,
                verbose=parsed.verbose,
                output_path=parsed.output,
            )
            return 0 if success else 1

        elif parsed.command == "validate-config":
            success = validate_config(parsed.config)
            return 0 if success else 1

        elif parsed.command == "show-status":
            success = show_status(parsed.data, parsed.ward)
            return 0 if success else 1

        else:
            parser.print_help()
            return 0

    except KeyboardInterrupt:
        print("\n操作已取消", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())