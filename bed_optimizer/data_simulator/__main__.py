"""CLI entry point for data simulator.

Usage:
    python -m bed_optimizer.data_simulator --output data/hospital_layout.json
"""
import argparse
import json
import sys
from pathlib import Path

from bed_optimizer.data_simulator.bed_generator import BedGenerator
from bed_optimizer.data_simulator.patient_generator import PatientGenerator
from bed_optimizer.data_simulator.occupancy_generator import OccupancyGenerator


def main():
    parser = argparse.ArgumentParser(description="生成医院住院模拟数据")
    parser.add_argument(
        "--output", "-o",
        default="data/hospital_layout.json",
        help="输出JSON文件路径"
    )
    parser.add_argument(
        "--num-patients",
        type=int,
        default=20,
        help="等待分配患者数量（默认20）"
    )
    parser.add_argument(
        "--occupancy-rate",
        type=float,
        default=None,
        help="床位占用率（默认0.7-0.9随机）"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="随机种子（默认42）"
    )

    args = parser.parse_args()

    # 生成数据
    bed_gen = BedGenerator(seed=args.seed)
    patient_gen = PatientGenerator(seed=args.seed)
    occupancy_gen = OccupancyGenerator(seed=args.seed)

    # 生成床位
    beds = bed_gen.generate_beds()

    # 生成等待患者
    waiting_patients = patient_gen.generate_patients(num_patients=args.num_patients)

    # 生成占用状态（70-90%）
    beds = occupancy_gen.generate_occupancy(beds, occupancy_rate=args.occupancy_rate)

    # 组合输出
    output_data = {
        "beds": [bed.to_dict() for bed in beds],
        "waiting_patients": [p.to_dict() for p in waiting_patients],
        "metadata": {
            "total_beds": len(beds),
            "occupied_beds": sum(1 for b in beds if b.is_occupied()),
            "vacant_beds": sum(1 for b in beds if b.is_vacant()),
            "locked_beds": sum(1 for b in beds if b.is_locked()),
            "waiting_count": len(waiting_patients),
            "seed": args.seed,
        }
    }

    # 写入文件
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"数据已生成: {output_path}")
    print(f"  总床位数: {output_data['metadata']['total_beds']}")
    print(f"  已占用: {output_data['metadata']['occupied_beds']}")
    print(f"  空床: {output_data['metadata']['vacant_beds']}")
    print(f"  锁定: {output_data['metadata']['locked_beds']}")
    print(f"  等待患者: {output_data['metadata']['waiting_count']}")


if __name__ == "__main__":
    main()