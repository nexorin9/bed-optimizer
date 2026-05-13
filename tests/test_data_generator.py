"""Tests for data generator module."""
import pytest
from bed_optimizer.data_simulator.bed_generator import BedGenerator
from bed_optimizer.data_simulator.patient_generator import PatientGenerator
from bed_optimizer.data_simulator.occupancy_generator import OccupancyGenerator
from bed_optimizer.models.bed import BedStatus


class TestBedGenerator:
    def test_generate_beds_count(self):
        gen = BedGenerator(seed=42)
        beds = gen.generate_beds()
        # 10 wards * (20-40 beds each) = 200-400 beds
        assert 200 <= len(beds) <= 400

    def test_generate_beds_unique_ids(self):
        gen = BedGenerator(seed=42)
        beds = gen.generate_beds()
        bed_ids = [b.bed_id for b in beds]
        assert len(set(bed_ids)) == len(bed_ids)  # all unique

    def test_generate_beds_wards(self):
        gen = BedGenerator(seed=42)
        beds = gen.generate_beds()
        ward_names = set(b.ward for b in beds)
        assert len(ward_names) == 10  # 10 wards expected

    def test_generate_beds_dict(self):
        gen = BedGenerator(seed=42)
        # generate_beds_dict calls generate_beds internally - verify dict structure
        beds_dict = gen.generate_beds_dict()
        assert isinstance(beds_dict, dict)
        assert len(beds_dict) > 0  # Should have beds
        # Verify all values are Bed objects
        for bed in beds_dict.values():
            assert hasattr(bed, 'bed_id')


class TestPatientGenerator:
    def test_generate_patients_count(self):
        gen = PatientGenerator(seed=42)
        patients = gen.generate_patients(num_patients=15)
        assert len(patients) == 15

    def test_generate_patients_unique_ids(self):
        gen = PatientGenerator(seed=42)
        patients = gen.generate_patients(num_patients=20)
        patient_ids = [p.patient_id for p in patients]
        assert len(set(patient_ids)) == len(patient_ids)

    def test_emergency_level_distribution(self):
        gen = PatientGenerator(seed=42)
        patients = gen.generate_patients(num_patients=100)

        level_1 = sum(1 for p in patients if p.emergency_level == 1)
        level_2 = sum(1 for p in patients if p.emergency_level == 2)
        level_3 = sum(1 for p in patients if p.emergency_level == 3)

        # 5% level 1, 15% level 2, 80% level 3
        assert 1 <= level_1 <= 10  # roughly 5%
        assert 5 <= level_2 <= 25  # roughly 15%
        assert 60 <= level_3 <= 90  # roughly 80%

    def test_wait_time_range(self):
        gen = PatientGenerator(seed=42)
        patients = gen.generate_patients(num_patients=50)
        for p in patients:
            assert 0 <= p.wait_time_hours <= 48

    def test_gender_valid(self):
        gen = PatientGenerator(seed=42)
        patients = gen.generate_patients(num_patients=30)
        for p in patients:
            assert p.gender in ("M", "F")


class TestOccupancyGenerator:
    def test_generate_occupancy_rate(self):
        gen = OccupancyGenerator(seed=42)
        bed_gen = BedGenerator(seed=42)
        beds = bed_gen.generate_beds()

        beds = gen.generate_occupancy(beds, occupancy_rate=0.8)

        occupied = sum(1 for b in beds if b.is_occupied())
        assert occupied == int(len(beds) * 0.8)

    def test_generate_occupancy_with_patients(self):
        gen = OccupancyGenerator(seed=42)
        bed_gen = BedGenerator(seed=42)
        patient_gen = PatientGenerator(seed=42)

        beds = bed_gen.generate_beds()
        patients = patient_gen.generate_patients(num_patients=100)

        beds = gen.generate_occupancy_with_patients(beds, patients, occupancy_rate=0.75)

        occupied = sum(1 for b in beds if b.is_occupied())
        # Should occupy min(75% of beds, len(patients)) = min(203, 100) = 100
        expected = min(int(len(beds) * 0.75), len(patients))
        assert occupied == expected

    def test_occupied_beds_have_patient_id(self):
        gen = OccupancyGenerator(seed=42)
        bed_gen = BedGenerator(seed=42)
        beds = bed_gen.generate_beds()

        beds = gen.generate_occupancy(beds, occupancy_rate=0.7)

        for bed in beds:
            if bed.is_occupied():
                assert bed.patient_id is not None