"""Tests for Bed model."""
import pytest
from datetime import datetime
from bed_optimizer.models.bed import Bed, BedStatus


def test_bed_vacant():
    bed = Bed(bed_id="A-001", ward="内科一病区", dept="心内科")
    assert bed.is_vacant()
    assert not bed.is_occupied()
    assert not bed.is_locked()


def test_bed_occupied():
    bed = Bed(
        bed_id="A-001", ward="内科一病区", dept="心内科",
        status=BedStatus.OCCUPIED, patient_id="P001", gender="男"
    )
    assert bed.is_occupied()
    assert not bed.is_vacant()


def test_bed_locked():
    bed = Bed(
        bed_id="A-001", ward="内科一病区", dept="心内科",
        status=BedStatus.LOCKED, locked_reason="隔离中"
    )
    assert bed.is_locked()
    assert not bed.is_vacant()


def test_bed_to_dict():
    bed = Bed(
        bed_id="A-001", ward="内科一病区", dept="心内科",
        status=BedStatus.OCCUPIED, patient_id="P001", gender="男",
        emergency_level=3
    )
    d = bed.to_dict()
    assert d["bed_id"] == "A-001"
    assert d["status"] == "occupied"
    assert d["patient_id"] == "P001"


def test_bed_from_dict():
    data = {
        "bed_id": "A-001",
        "ward": "内科一病区",
        "dept": "心内科",
        "status": "occupied",
        "patient_id": "P001",
        "gender": "男",
        "emergency_level": 2
    }
    bed = Bed.from_dict(data)
    assert bed.bed_id == "A-001"
    assert bed.status == BedStatus.OCCUPIED
    assert bed.emergency_level == 2