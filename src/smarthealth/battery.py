"""Collect battery health information from sysfs (Linux)."""

from pathlib import Path
from typing import Optional

from smarthealth.models import DeviceHealth, DeviceType


class BatteryCollector:
    """Collects battery health from /sys/class/power_supply."""

    def list_batteries(self) -> list[str]:
        """Return paths of battery power supplies."""
        base = Path("/sys/class/power_supply")
        if not base.exists():
            return []
        batteries = []
        for entry in base.iterdir():
            if not entry.is_dir():
                continue
            type_path = entry / "type"
            if type_path.exists():
                try:
                    if type_path.read_text(encoding="utf-8").strip().lower() == "battery":
                        batteries.append(str(entry))
                except OSError:
                    continue
        return batteries

    def collect(self, path: str) -> Optional[DeviceHealth]:
        """Collect health data for one battery path."""
        p = Path(path)
        if not p.exists():
            return None
        try:
            model = (
                self._read_text(p / "model_name")
                or self._read_text(p / "manufacturer")
                or "Battery"
            )
            # Prefer energy_* (Wh), fall back to charge_* (mAh)
            full = self._read_int(p / "energy_full") or self._read_int(p / "charge_full")
            design = (
                self._read_int(p / "energy_full_design")
                or self._read_int(p / "charge_full_design")
            )
            health_percent = None
            if full is not None and design is not None and design > 0:
                health_percent = round((full / design) * 100.0, 1)

            cycle_count = self._read_int(p / "cycle_count")
            charge_percent = self._read_int(p / "capacity")
            battery_status = self._read_text(p / "status")
            temperature = self._read_int(p / "temp")  # sometimes present, in tenths of °C
            if temperature is not None and temperature > 1000:
                temperature = temperature // 10  # normalize if in 0.1 °C

            return DeviceHealth(
                device_path=path,
                model=model,
                device_type=DeviceType.BATTERY,
                health_percent=health_percent,
                cycle_count=cycle_count,
                charge_percent=charge_percent,
                battery_status=battery_status,
                temperature_c=temperature,
            )
        except OSError:
            return None

    @staticmethod
    def _read_text(path: Path) -> Optional[str]:
        if not path.exists():
            return None
        try:
            return path.read_text(encoding="utf-8").strip() or None
        except OSError:
            return None

    @staticmethod
    def _read_int(path: Path) -> Optional[int]:
        text = BatteryCollector._read_text(path)
        if text and text.lstrip("-").isdigit():
            try:
                return int(text)
            except ValueError:
                return None
        return None
