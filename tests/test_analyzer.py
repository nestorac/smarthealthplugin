"""Tests for the health analyzer."""

from smarthealth.analyzer import HealthAnalyzer
from smarthealth.models import DeviceHealth, DeviceType, HealthStatus


def test_overall_failed_is_critical():
    analyzer = HealthAnalyzer()
    health = DeviceHealth(
        device_path="/dev/sda",
        overall_passed=False,
    )
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.CRITICAL
