#!/usr/bin/env python3
"""Safe demo script that shows how the analyzer classifies different device scenarios.

This script does not touch real disks or require root. It only constructs
example DeviceHealth objects and runs them through the analyzer.
"""

import sys
from pathlib import Path

# Allow running from the repository root without installing the package
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from smarthealth.analyzer import HealthAnalyzer
from smarthealth.models import DeviceHealth, DeviceType, SmartAttribute


def make_scenarios() -> list[tuple[str, DeviceHealth]]:
    """Return a list of (description, DeviceHealth) pairs."""
    return [
        (
            "Healthy NVMe SSD",
            DeviceHealth(
                device_path="/dev/nvme0n1",
                model="Samsung SSD 980 PRO",
                device_type=DeviceType.NVME,
                overall_passed=True,
                temperature_c=41,
                percentage_used=8,
                available_spare=100,
                available_spare_threshold=10,
                critical_warning=0,
                media_errors=0,
                power_on_hours=4200,
            ),
        ),
        (
            "NVMe with moderate wear",
            DeviceHealth(
                device_path="/dev/nvme0n1",
                model="WD Black SN850",
                device_type=DeviceType.NVME,
                overall_passed=True,
                temperature_c=48,
                percentage_used=78,
                available_spare=92,
                available_spare_threshold=10,
                critical_warning=0,
                media_errors=0,
            ),
        ),
        (
            "NVMe Critical Warning + high wear",
            DeviceHealth(
                device_path="/dev/nvme1n1",
                model="Crucial P5",
                device_type=DeviceType.NVME,
                overall_passed=True,
                temperature_c=55,
                percentage_used=96,
                available_spare=15,
                available_spare_threshold=10,
                critical_warning=0x02,
                media_errors=3,
            ),
        ),
        (
            "Healthy HDD",
            DeviceHealth(
                device_path="/dev/sda",
                model="Seagate Barracuda",
                device_type=DeviceType.HDD,
                overall_passed=True,
                temperature_c=35,
                power_on_hours=18500,
                attributes=[
                    SmartAttribute(id=5, name="Reallocated_Sector_Ct", raw_value=0, value=100),
                    SmartAttribute(id=9, name="Power_On_Hours", raw_value=18500),
                    SmartAttribute(id=194, name="Temperature_Celsius", raw_value=35),
                ],
            ),
        ),
        (
            "HDD with reallocated sectors (warning)",
            DeviceHealth(
                device_path="/dev/sdb",
                model="WD Blue",
                device_type=DeviceType.HDD,
                overall_passed=True,
                temperature_c=39,
                attributes=[
                    SmartAttribute(
                        id=5,
                        name="Reallocated_Sector_Ct",
                        raw_value=4,
                        value=100,
                        when_failed="-",
                    ),
                    SmartAttribute(id=197, name="Current_Pending_Sector", raw_value=0),
                ],
            ),
        ),
        (
            "HDD with pending sectors FAILING_NOW (critical)",
            DeviceHealth(
                device_path="/dev/sdc",
                model="Toshiba DT01",
                device_type=DeviceType.HDD,
                overall_passed=True,
                temperature_c=44,
                attributes=[
                    SmartAttribute(
                        id=197,
                        name="Current_Pending_Sector",
                        raw_value=12,
                        value=90,
                        when_failed="FAILING_NOW",
                    ),
                ],
            ),
        ),
        (
            "SATA SSD with low wear indicator",
            DeviceHealth(
                device_path="/dev/sdd",
                model="Samsung 860 EVO",
                device_type=DeviceType.SSD_SATA,
                overall_passed=True,
                temperature_c=38,
                attributes=[
                    SmartAttribute(id=177, name="Wear_Leveling_Count", value=22, raw_value=22),
                    SmartAttribute(id=5, name="Reallocated_Sector_Ct", raw_value=0),
                ],
            ),
        ),
        (
            "Very hot drive (critical)",
            DeviceHealth(
                device_path="/dev/nvme0n1",
                device_type=DeviceType.NVME,
                overall_passed=True,
                temperature_c=84,
                percentage_used=20,
                critical_warning=0,
            ),
        ),
    ]


def main() -> None:
    analyzer = HealthAnalyzer()
    scenarios = make_scenarios()

    print("SmartHealth Plugin — Analyzer Demo")
    print("=" * 50)
    print()

    for description, health in scenarios:
        result = analyzer.analyze(health)
        color = {
            "good": "GREEN",
            "warning": "ORANGE",
            "critical": "RED",
            "unknown": "UNKNOWN",
        }.get(result.status.value, result.status.value)

        print(f"Scenario: {description}")
        print(f"  Device : {result.device_path} ({result.model or 'unknown model'})")
        print(f"  Status : {color}")
        if result.notes:
            print("  Notes  :")
            for note in result.notes:
                print(f"           - {note}")
        else:
            print("  Notes  : (none)")
        print()


if __name__ == "__main__":
    main()
