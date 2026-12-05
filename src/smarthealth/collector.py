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
        # TODO: implement smartctl --scan or --scan-open
        return []

    def collect(self, device_path: str) -> Optional[DeviceHealth]:
        """Collect SMART data for a single device."""
        # TODO: run smartctl -x --json and parse
        # Example command:
        # subprocess.run([self.smartctl_path, "-x", "--json", device_path], ...)
        return None

    def _parse_smartctl_json(self, data: dict, device_path: str) -> DeviceHealth:
        """Parse smartctl JSON output into a DeviceHealth model."""
        # TODO: implement parsing for ATA and NVMe
        return DeviceHealth(device_path=device_path)
