"""Tests for the health analyzer."""

import pytest

from smarthealth.analyzer import HealthAnalyzer
from smarthealth.models import DeviceHealth, DeviceType, HealthStatus, SmartAttribute


@pytest.fixture
def analyzer():
    return HealthAnalyzer()


def test_overall_failed_is_critical(analyzer):
    health = DeviceHealth(device_path="/dev/sda", overall_passed=False)
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.CRITICAL
    assert any("FAILED" in note for note in result.notes)


def test_healthy_nvme_is_good(analyzer):
    health = DeviceHealth(
        device_path="/dev/nvme0n1",
        device_type=DeviceType.NVME,
        overall_passed=True,
        temperature_c=42,
        percentage_used=12,
        available_spare=100,
        available_spare_threshold=10,
        critical_warning=0,
        media_errors=0,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.GOOD


def test_nvme_critical_warning_is_critical(analyzer):
    health = DeviceHealth(
        device_path="/dev/nvme0n1",
        device_type=DeviceType.NVME,
        overall_passed=True,
        critical_warning=0x04,
        percentage_used=10,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.CRITICAL
    assert any("Critical Warning" in note for note in result.notes)


def test_nvme_high_percentage_used_is_critical(analyzer):
    health = DeviceHealth(
        device_path="/dev/nvme0n1",
        device_type=DeviceType.NVME,
        overall_passed=True,
        percentage_used=97,
        critical_warning=0,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.CRITICAL


def test_nvme_moderate_percentage_used_is_warning(analyzer):
    health = DeviceHealth(
        device_path="/dev/nvme0n1",
        device_type=DeviceType.NVME,
        overall_passed=True,
        percentage_used=75,
        critical_warning=0,
        available_spare=100,
        available_spare_threshold=5,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.WARNING


def test_nvme_low_spare_is_critical(analyzer):
    health = DeviceHealth(
        device_path="/dev/nvme0n1",
        device_type=DeviceType.NVME,
        overall_passed=True,
        available_spare=8,
        available_spare_threshold=10,
        critical_warning=0,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.CRITICAL


def test_high_temperature_is_critical(analyzer):
    health = DeviceHealth(
        device_path="/dev/sda",
        overall_passed=True,
        temperature_c=82,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.CRITICAL
    assert any("Temperature very high" in note for note in result.notes)


def test_elevated_temperature_is_warning(analyzer):
    health = DeviceHealth(
        device_path="/dev/sda",
        overall_passed=True,
        temperature_c=68,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.WARNING


def test_ata_reallocated_sectors_warning(analyzer):
    attr = SmartAttribute(
        id=5,
        name="Reallocated_Sector_Ct",
        raw_value=3,
        when_failed="-",
    )
    health = DeviceHealth(
        device_path="/dev/sda",
        device_type=DeviceType.HDD,
        overall_passed=True,
        attributes=[attr],
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.WARNING
    assert any("raw value" in note for note in result.notes)


def test_ata_failing_now_is_critical(analyzer):
    attr = SmartAttribute(
        id=197,
        name="Current_Pending_Sector",
        raw_value=5,
        when_failed="FAILING_NOW",
    )
    health = DeviceHealth(
        device_path="/dev/sda",
        overall_passed=True,
        attributes=[attr],
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.CRITICAL
    assert any("FAILING_NOW" in note for note in result.notes)


def test_ssd_low_wear_indicator_is_warning(analyzer):
    attr = SmartAttribute(
        id=177,
        name="Wear_Leveling_Count",
        value=25,
    )
    health = DeviceHealth(
        device_path="/dev/sda",
        device_type=DeviceType.SSD_SATA,
        overall_passed=True,
        attributes=[attr],
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.WARNING
