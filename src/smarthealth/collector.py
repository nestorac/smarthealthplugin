"""Collect SMART data from storage devices using smartctl."""

import json
import subprocess
from typing import Optional

from smarthealth.models import DeviceHealth, DeviceType, SmartAttribute


class SmartCollector:
    """Collects SMART information via smartctl."""

    def __init__(self, smartctl_path: str = "smartctl"):
        self.smartctl_path = smartctl_path

    def list_devices(self) -> list[str]:
        """Return a list of device paths that support SMART."""
        try:
            result = subprocess.run(
                [self.smartctl_path, "--scan", "--json"],
                capture_output=True,
                text=True,
                check=False,
                timeout=15,
            )
            if result.returncode != 0 and not result.stdout:
                return []
            data = json.loads(result.stdout)
            devices = data.get("devices", [])
            return [d["name"] for d in devices if "name" in d]
        except (subprocess.SubprocessError, json.JSONDecodeError, KeyError, OSError):
            return []

    def collect(self, device_path: str) -> Optional[DeviceHealth]:
        """Collect SMART data for a single device."""
        try:
            result = subprocess.run(
                [self.smartctl_path, "-x", "--json", device_path],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
            if not result.stdout:
                return None
            data = json.loads(result.stdout)
            return self._parse_smartctl_json(data, device_path)
        except (subprocess.SubprocessError, json.JSONDecodeError, OSError):
            return None

    def parse_json(self, json_text: str, device_path: str = "/dev/unknown") -> Optional[DeviceHealth]:
        """Parse a smartctl JSON string (useful for tests)."""
        try:
            data = json.loads(json_text)
            return self._parse_smartctl_json(data, device_path)
        except json.JSONDecodeError:
            return None

    def _parse_smartctl_json(self, data: dict, device_path: str) -> DeviceHealth:
        """Parse smartctl JSON output into a DeviceHealth model."""
        device_info = data.get("device", {})
        model = (
            data.get("model_name")
            or data.get("model_family")
            or device_info.get("model_name")
        )
        serial = data.get("serial_number")

        smart_status = data.get("smart_status", {})
        overall_passed = smart_status.get("passed")

        device_type_str = device_info.get("type", "").lower()
        protocol = device_info.get("protocol", "").lower()

        if device_type_str == "nvme" or protocol == "nvme":
            return self._parse_nvme(data, device_path, model, serial, overall_passed)
        else:
            return self._parse_ata(data, device_path, model, serial, overall_passed)

    def _parse_nvme(
        self,
        data: dict,
        device_path: str,
        model: Optional[str],
        serial: Optional[str],
        overall_passed: Optional[bool],
    ) -> DeviceHealth:
        log = data.get("nvme_smart_health_information_log", {})

        return DeviceHealth(
            device_path=device_path,
            model=model,
            serial=serial,
            device_type=DeviceType.NVME,
            overall_passed=overall_passed,
            temperature_c=log.get("temperature"),
            power_on_hours=log.get("power_on_hours"),
            percentage_used=log.get("percentage_used"),
            available_spare=log.get("available_spare"),
            available_spare_threshold=log.get("available_spare_threshold"),
            critical_warning=log.get("critical_warning"),
            media_errors=log.get("media_errors") or log.get("media_and_data_integrity_errors"),
        )

    def _parse_ata(
        self,
        data: dict,
        device_path: str,
        model: Optional[str],
        serial: Optional[str],
        overall_passed: Optional[bool],
    ) -> DeviceHealth:
        # Determine HDD vs SSD roughly
        rotation_rate = data.get("rotation_rate")
        device_type = DeviceType.HDD
        if rotation_rate == 0 or "ssd" in (model or "").lower():
            device_type = DeviceType.SSD_SATA

        temperature = None
        power_on_hours = None
        attributes: list[SmartAttribute] = []

        table = data.get("ata_smart_attributes", {}).get("table", [])
        for item in table:
            raw = item.get("raw", {})
            raw_value = raw.get("value") if isinstance(raw, dict) else None
            attr = SmartAttribute(
                id=item.get("id"),
                name=item.get("name", "unknown"),
                value=item.get("value"),
                worst=item.get("worst"),
                thresh=item.get("thresh"),
                raw=raw.get("string") if isinstance(raw, dict) else str(raw),
                raw_value=raw_value if isinstance(raw_value, int) else None,
                when_failed=item.get("when_failed"),
            )
            attributes.append(attr)

            # Extract common values
            if attr.id == 194:  # Temperature
                temperature = attr.raw_value
            elif attr.id == 9:  # Power on hours
                power_on_hours = attr.raw_value

        return DeviceHealth(
            device_path=device_path,
            model=model,
            serial=serial,
            device_type=device_type,
            overall_passed=overall_passed,
            temperature_c=temperature,
            power_on_hours=power_on_hours,
            attributes=attributes,
        )
