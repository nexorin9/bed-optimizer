"""
Table formatter for CLI output.
"""
from typing import List, Dict


class TableFormatter:
    """Formats data as ASCII table for CLI output."""

    def __init__(self, headers: List[str], alignments: List[str] = None):
        """Initialize table formatter.

        Args:
            headers: List of column header names
            alignments: List of alignments ('l', 'c', 'r') - default: left
        """
        self.headers = headers
        self.alignments = alignments or ["l"] * len(headers)
        self.rows: List[List[str]] = []

    def add_row(self, row: List[str]):
        """Add a row of data."""
        self.rows.append(row)

    def _format_cell(self, value: str, width: int, align: str) -> str:
        """Format a single cell with padding."""
        value = str(value)
        if len(value) > width:
            value = value[:width - 3] + "..."

        spaces = width - len(value)
        if align == "r":
            return " " * spaces + value
        elif align == "c":
            left = spaces // 2
            right = spaces - left
            return " " * left + value + " " * right
        else:
            return value + " " * spaces

    def render(self) -> str:
        """Render the table as string."""
        if not self.rows:
            return ""

        # Calculate column widths
        widths = [len(h) for h in self.headers]
        for row in self.rows:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(str(cell)))

        # Build separator
        sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

        # Build header
        header_cells = [
            self._format_cell(self.headers[i], widths[i], self.alignments[i])
            for i in range(len(self.headers))
        ]
        header_line = "|" + "|".join(" " + h for h in header_cells) + "|"

        lines = [sep, header_line, sep]

        # Build rows
        for row in self.rows:
            row_cells = [
                self._format_cell(str(row[i]) if i < len(row) else "", widths[i], self.alignments[i])
                for i in range(len(self.headers))
            ]
            lines.append("|" + "|".join(" " + c for c in row_cells) + "|")
            lines.append(sep)

        return "\n".join(lines)


def format_assignment_table(assignments: Dict[str, str], patients: List[dict], beds: List[dict]) -> str:
    """Format bed assignments as a table.

    Args:
        assignments: Dict mapping patient_id to bed_id
        patients: List of patient dicts
        beds: List of bed dicts

    Returns:
        Formatted table string
    """
    # Create lookup maps
    patient_map = {p["patient_id"]: p for p in patients}
    bed_map = {b["bed_id"]: b for b in beds}

    formatter = TableFormatter(
        headers=["患者ID", "姓名", "科室", "急诊级别", "等待时长(h)", "分配床位", "病区"],
        alignments=["l", "l", "l", "c", "r", "l", "l"]
    )

    for patient_id, bed_id in sorted(assignments.items()):
        patient = patient_map.get(patient_id, {})
        bed = bed_map.get(bed_id, {})

        formatter.add_row([
            patient_id,
            patient.get("name", "未知"),
            patient.get("dept", "未知"),
            patient.get("emergency_level", "-"),
            f"{patient.get('wait_time_hours', 0):.1f}",
            bed_id,
            bed.get("ward", "未知"),
        ])

    return formatter.render()


def format_status_summary(beds: List[dict], patients: List[dict]) -> str:
    """Format overall status summary."""
    total_beds = len(beds)
    vacant = sum(1 for b in beds if b.get("status") == "vacant")
    occupied = sum(1 for b in beds if b.get("status") == "occupied")
    locked = sum(1 for b in beds if b.get("status") == "locked")

    waiting = len(patients)

    lines = [
        "",
        "=" * 50,
        f"床位状态概览",
        "=" * 50,
        f"总床位数: {total_beds}",
        f"空床: {vacant} | 占用: {occupied} | 锁定: {locked}",
        f"等待分配患者: {waiting}",
        "",
    ]

    return "\n".join(lines)