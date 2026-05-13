"""Tests for Department model."""
import pytest
from bed_optimizer.models.department import Department


def test_department_basic():
    dept = Department(dept_id="D01", name="心内科", quota=30)
    assert dept.available_beds() == 30
    assert dept.occupancy_rate() == 0.0


def test_department_occupied():
    dept = Department(dept_id="D01", name="心内科", quota=30, occupied=20)
    assert dept.available_beds() == 10
    assert abs(dept.occupancy_rate() - 0.667) < 0.01


def test_department_with_emergency_reserve():
    dept = Department(
        dept_id="D01", name="心内科", quota=30, occupied=20, emergency_beds=5
    )
    assert dept.available_beds() == 5


def test_department_to_dict():
    dept = Department(dept_id="D01", name="心内科", quota=30, occupied=15)
    d = dept.to_dict()
    assert d["dept_id"] == "D01"
    assert d["quota"] == 30
    assert d["occupied"] == 15


def test_department_from_dict():
    data = {"dept_id": "D01", "name": "心内科", "quota": 30, "occupied": 18}
    dept = Department.from_dict(data)
    assert dept.quota == 30
    assert dept.available_beds() == 12