"""Tests for battery collector and analysis."""

from pathlib import Path

from smarthealth.analyzer import HealthAnalyzer
from smarthealth.battery import BatteryCollector
from smarthealth.models import DeviceType, HealthStatus


def test_battery_collect_and_analyze(tmp_path: Path):
    """Simulate a battery in sysfs and verify collection + analysis."""
    bat = tmp_path / "BAT0"
    bat.mkdir()
    (bat / "type").write_text("Battery\n")
    (bat / "model_name").write_text("Example Battery\n")
    (bat / "energy_full").write_text("45000\n")
    (bat / "energy_full_design").write_text("50000\n")
    (bat / "cycle_count").write_text("250\n")
    (bat / "capacity").write_text("80\n")
    (bat / "status").write_text("Discharging\n")

    collector = BatteryCollector()
    health = collector.collect(str(bat))

    assert health is not None
    assert health.device_type == DeviceType.BATTERY
    assert health.model == "Example Battery"
    assert health.health_percent == 90.0
    assert health.cycle_count == 250
    assert health.charge_percent == 80
    assert health.battery_status == "Discharging"

    analyzer = HealthAnalyzer()
    analyzed = analyzer.analyze(health)
    assert analyzed.status == HealthStatus.GOOD
    assert any("90.0%" in note or "capacity" in note.lower() for note in analyzed.notes)


def test_battery_low_capacity_warning():
    from smarthealth.models import DeviceHealth

    health = DeviceHealth(
        device_path="/sys/class/power_supply/BAT0",
        model="Worn Battery",
        device_type=DeviceType.BATTERY,
        health_percent=65.0,
        cycle_count=300,
    )
    analyzer = HealthAnalyzer()
    result = analyzer.analyze(health)
    assert result.status == HealthStatus.WARNING
    assert any("65.0%" in note for note in result.notes)
