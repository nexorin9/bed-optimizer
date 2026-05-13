"""Tests for constraint rules."""
import pytest
from bed_optimizer.models.bed import Bed, BedStatus
from bed_optimizer.models.patient import Patient
from bed_optimizer.rules.emergency_priority import EmergencyPriorityConstraint
from bed_optimizer.rules.gender_separation import GenderSeparationConstraint
from bed_optimizer.rules.waittime_optimization import WaitTimeOptimization
from bed_optimizer.rules.load_balancing import LoadBalancingConstraint


def make_bed(bed_id, ward="内科一病区", dept="心内科", status=BedStatus.VACANT, patient_id=None, gender=None):
    return Bed(bed_id=bed_id, ward=ward, dept=dept, status=status, patient_id=patient_id, gender=gender)


def make_patient(patient_id, dept="心内科", gender="M", emergency_level=3, wait_time_hours=0.0):
    return Patient(
        patient_id=patient_id,
        name=f"患者{patient_id}",
        gender=gender,
        age=60,
        dept=dept,
        emergency_level=emergency_level,
        wait_time_hours=wait_time_hours,
    )


class TestEmergencyPriorityConstraint:
    def test_emergency_patient_cost(self):
        constraint = EmergencyPriorityConstraint(weight=10.0)
        beds = {"B001": make_bed("B001")}
        patients = {
            "P1": make_patient("P1", emergency_level=1, wait_time_hours=2.0),
        }
        assignment = {"P1": "B001"}

        cost = constraint.evaluate(assignment, beds, patients)
        # emergency_level=1, wait=2h, weight=10, factor=2 -> 2 * 10 * 2 = 40
        assert cost == 40.0

    def test_normal_patient_no_cost(self):
        constraint = EmergencyPriorityConstraint(weight=10.0)
        beds = {"B001": make_bed("B001")}
        patients = {
            "P1": make_patient("P1", emergency_level=3, wait_time_hours=5.0),
        }
        assignment = {"P1": "B001"}

        cost = constraint.evaluate(assignment, beds, patients)
        # emergency_level=3 不触发急诊约束
        assert cost == 0.0


class TestGenderSeparationConstraint:
    def test_same_gender_no_cost(self):
        constraint = GenderSeparationConstraint(weight=100.0)
        beds = {
            "B001": make_bed("B001", ward="内科一病区"),
            "B002": make_bed("B002", ward="内科一病区"),
        }
        patients = {
            "P1": make_patient("P1", gender="M"),
            "P2": make_patient("P2", gender="M"),
        }
        assignment = {"P1": "B001", "P2": "B002"}

        cost = constraint.evaluate(assignment, beds, patients)
        assert cost == 0.0

    def test_mixed_gender_cost(self):
        constraint = GenderSeparationConstraint(weight=100.0)
        beds = {
            "B001": make_bed("B001", ward="内科一病区"),
            "B002": make_bed("B002", ward="内科一病区"),
        }
        patients = {
            "P1": make_patient("P1", gender="M"),
            "P2": make_patient("P2", gender="F"),
        }
        assignment = {"P1": "B001", "P2": "B002"}

        cost = constraint.evaluate(assignment, beds, patients)
        # 同一病区有2种性别，成本 = 100 * 2 = 200
        assert cost == 200.0


class TestWaitTimeOptimization:
    def test_wait_time_cost(self):
        constraint = WaitTimeOptimization(weight=1.0)
        beds = {"B001": make_bed("B001")}
        patients = {
            "P1": make_patient("P1", wait_time_hours=3.0),
        }
        assignment = {"P1": "B001"}

        cost = constraint.evaluate(assignment, beds, patients)
        assert cost == 3.0

    def test_multiple_patients(self):
        constraint = WaitTimeOptimization(weight=2.0)
        beds = {
            "B001": make_bed("B001"),
            "B002": make_bed("B002"),
        }
        patients = {
            "P1": make_patient("P1", wait_time_hours=1.0),
            "P2": make_patient("P2", wait_time_hours=2.0),
        }
        assignment = {"P1": "B001", "P2": "B002"}

        cost = constraint.evaluate(assignment, beds, patients)
        # 1*2 + 2*2 = 6
        assert cost == 6.0


class TestLoadBalancingConstraint:
    def test_empty_wards(self):
        constraint = LoadBalancingConstraint(weight=1.0)
        beds = {}
        patients = {}
        assignment = {}

        cost = constraint.evaluate(assignment, beds, patients)
        assert cost == 0.0

    def test_balanced_wards(self):
        constraint = LoadBalancingConstraint(weight=1.0)
        beds = {
            "B001": make_bed("B001", ward="内科一", status=BedStatus.OCCUPIED, patient_id="P1"),
            "B002": make_bed("B002", ward="内科一", status=BedStatus.VACANT),
            "B003": make_bed("B003", ward="内科二", status=BedStatus.OCCUPIED, patient_id="P2"),
            "B004": make_bed("B004", ward="内科二", status=BedStatus.VACANT),
        }
        patients = {
            "P1": make_patient("P1"),
            "P2": make_patient("P2"),
        }
        assignment = {"P1": "B001", "P2": "B003"}

        cost = constraint.evaluate(assignment, beds, patients)
        # 两个病区都是50%占用率，方差=0
        assert cost == 0.0