"""Tests for Patient model."""
import pytest
from bed_optimizer.models.patient import Patient


def test_patient_basic():
    p = Patient(
        patient_id="P001", name="张三", gender="男", age=65, dept="心内科"
    )
    assert p.patient_id == "P001"
    assert p.emergency_level == 3
    assert not p.is_emergency()


def test_patient_emergency():
    p = Patient(
        patient_id="P002", name="李四", gender="女", age=72, dept="急诊",
        emergency_level=1
    )
    assert p.is_emergency()


def test_patient_to_dict():
    p = Patient(
        patient_id="P001", name="张三", gender="男", age=65, dept="心内科",
        wait_time_hours=2.5, diagnosis="冠心病"
    )
    d = p.to_dict()
    assert d["patient_id"] == "P001"
    assert d["wait_time_hours"] == 2.5
    assert d["diagnosis"] == "冠心病"


def test_patient_from_dict():
    data = {
        "patient_id": "P001",
        "name": "张三",
        "gender": "男",
        "age": 65,
        "dept": "心内科",
        "emergency_level": 2,
        "wait_time_hours": 1.5
    }
    p = Patient.from_dict(data)
    assert p.emergency_level == 2
    assert p.wait_time_hours == 1.5
