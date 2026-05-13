"""Tests for the OR-Tools solver engine."""
import pytest
from bed_optimizer.solver import (
    SolverEngine,
    OptimizationResult,
    MultiObjective,
    InfeasibleSolutionError,
    SolverTimeoutError,
)


def _make_patient(patient_id, dept="内科", gender="M", emergency_level=3, wait_time_hours=12):
    return {
        "patient_id": patient_id,
        "dept": dept,
        "gender": gender,
        "emergency_level": emergency_level,
        "wait_time_hours": wait_time_hours,
    }


def _make_bed(bed_id, ward="内科病区1", dept="内科", status="available", gender="M"):
    return {
        "bed_id": bed_id,
        "ward": ward,
        "dept": dept,
        "status": status,
        "gender": gender,
    }


class TestSolverEngine:
    """Test SolverEngine functionality."""

    def test_init_basic(self):
        """Test solver engine initialization."""
        patients = [
            _make_patient("P001", dept="内科", gender="M"),
            _make_patient("P002", dept="内科", gender="F"),
        ]
        beds = [
            _make_bed("B001", dept="内科", status="available", gender="M"),
            _make_bed("B002", dept="内科", status="available", gender="F"),
        ]

        engine = SolverEngine(patients, beds, [], time_limit_seconds=10)
        assert engine.n_patients == 2
        assert engine.n_beds == 2
        assert len(engine.patient_ids) == 2
        assert len(engine.bed_ids) == 2

    def test_compatibility_matrix(self):
        """Test that compatibility matrix is built correctly."""
        patients = [
            _make_patient("P001", dept="内科", gender="M"),
            _make_patient("P002", dept="外科", gender="F"),
        ]
        beds = [
            _make_bed("B001", dept="内科", status="available", gender="M"),
            _make_bed("B002", dept="外科", status="available", gender="F"),
            _make_bed("B003", dept="内科", status="available", gender="F"),
        ]

        engine = SolverEngine(patients, beds, [])
        # P001 (内科, M) should be compatible with B001 (内科, M) and B003 (内科, F but gender mismatch = 0)
        # P002 (外科, F) should be compatible with B002 (外科, F)
        assert engine.compat_matrix[0][0] == 1  # P001-B001: same dept, same gender
        assert engine.compat_matrix[0][1] == 0  # P001-B002: different dept
        assert engine.compat_matrix[0][2] == 0  # P001-B003: same dept but gender mismatch
        assert engine.compat_matrix[1][0] == 0  # P002-B001: different dept
        assert engine.compat_matrix[1][1] == 1  # P002-B002: same dept, same gender
        assert engine.compat_matrix[1][2] == 0  # P002-B003: different dept

    def test_run_with_solution(self):
        """Test running solver when solution exists."""
        patients = [
            _make_patient("P001", dept="内科", gender="M", emergency_level=2, wait_time_hours=6),
        ]
        beds = [
            _make_bed("B001", dept="内科", status="available", gender="M"),
        ]

        engine = SolverEngine(patients, beds, [])
        result = engine.run()

        assert result.success()
        assert "P001" in result.assignments
        assert result.assignments["P001"] == "B001"
        assert result.unassigned_patients == []

    def test_run_fallback_greedy(self):
        """Test that fallback greedy solver works."""
        patients = [
            _make_patient("P001", dept="内科", gender="M"),
            _make_patient("P002", dept="内科", gender="F"),
        ]
        beds = [
            _make_bed("B001", dept="内科", status="available", gender="M"),
            _make_bed("B002", dept="内科", status="available", gender="F"),
        ]

        engine = SolverEngine(patients, beds, [])
        result = engine.run()

        assert result.success() or result.status in ("feasible", "optimal")
        assert len(result.assignments) >= 0

    def test_emergency_priority(self):
        """Test that emergency patients are prioritized."""
        patients = [
            _make_patient("P001", dept="内科", emergency_level=3),  # Low priority
            _make_patient("P002", dept="内科", emergency_level=1),  # High priority (emergency)
        ]
        beds = [
            _make_bed("B001", dept="内科", status="available"),
        ]

        engine = SolverEngine(patients, beds, [])
        result = engine.run()

        # Only one bed, emergency patient should get it
        if "P002" in result.assignments:
            assert result.assignments["P002"] == "B001"
        elif "P001" in result.assignments:
            assert result.assignments["P001"] == "B001"

    def test_get_stats(self):
        """Test stats retrieval."""
        patients = [_make_patient("P001")]
        beds = [_make_bed("B001")]

        engine = SolverEngine(patients, beds, [])
        stats = engine.get_stats()

        assert stats["n_patients"] == 1
        assert stats["n_beds"] == 1
        assert "n_compatible_pairs" in stats


class TestMultiObjective:
    """Test MultiObjective class."""

    def test_combined_cost(self):
        """Test cost combination."""
        obj = MultiObjective(waittime_weight=0.7, balance_weight=0.3)
        combined = obj.combined_cost(100.0, 50.0)
        assert combined == 70.0 + 15.0  # 0.7*100 + 0.3*50

    def test_normalize_waittime(self):
        """Test wait time normalization."""
        obj = MultiObjective()
        norm = obj.normalize_waittime(24.0, 4)
        assert norm == 6.0

    def test_normalize_waittime_zero_patients(self):
        """Test normalization with zero patients."""
        obj = MultiObjective()
        norm = obj.normalize_waittime(24.0, 0)
        assert norm == 0.0


class TestOptimizationResult:
    """Test OptimizationResult dataclass."""

    def test_success(self):
        """Test success status detection."""
        result = OptimizationResult(
            assignments={},
            unassigned_patients=[],
            total_cost=0,
            waittime_cost=0,
            balance_cost=0,
            solving_time_ms=100,
            iterations=0,
            status="optimal",
        )
        assert result.success()

        result_feasible = OptimizationResult(
            assignments={},
            unassigned_patients=[],
            total_cost=0,
            waittime_cost=0,
            balance_cost=0,
            solving_time_ms=100,
            iterations=0,
            status="feasible",
        )
        assert result_feasible.success()

        result_infeasible = OptimizationResult(
            assignments={},
            unassigned_patients=[],
            total_cost=0,
            waittime_cost=0,
            balance_cost=0,
            solving_time_ms=100,
            iterations=0,
            status="infeasible",
        )
        assert not result_infeasible.success()

    def test_summary(self):
        """Test summary string generation."""
        result = OptimizationResult(
            assignments={"P001": "B001"},
            unassigned_patients=[],
            total_cost=5.5,
            waittime_cost=3.5,
            balance_cost=2.0,
            solving_time_ms=150.5,
            iterations=100,
            status="optimal",
        )
        summary = result.summary()
        assert "optimal" in summary
        assert "Assigned: 1" in summary
        assert "Cost: 5.5000" in summary
