"""Data models for devices and health status."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class HealthStatus(str, Enum):
    """Overall health status of a device."""

    GOOD = "good"          # Green
    WARNING = "warning"    # Orange
    CRITICAL = "critical"  # Red
    UNKNOWN = "unknown"


class DeviceType(str, Enum):
    """Type of device."""

    HDD = "hdd"
    SSD_SATA = "ssd_sata"
    NVME = "nvme"
    BATTERY = "battery"
    UNKNOWN = "unknown"


class SmartAttribute(BaseModel):
    """A single SMART attribute."""

    id: Optional[int] = None
    name: str
    value: Optional[int] = None
    worst: Optional[int] = None
    thresh: Optional[int] = None
    raw: Optional[str] = None
    raw_value: Optional[int] = None  # parsed numeric raw when possible
    when_failed: Optional[str] = None


class DeviceHealth(BaseModel):
    """Health information for a single device (storage or battery)."""

    device_path: str
    model: Optional[str] = None
    serial: Optional[str] = None
    device_type: DeviceType = DeviceType.UNKNOWN
    status: HealthStatus = HealthStatus.UNKNOWN
    overall_passed: Optional[bool] = None
    temperature_c: Optional[int] = None
    power_on_hours: Optional[int] = None
    percentage_used: Optional[int] = None  # NVMe / wear percentage
    available_spare: Optional[int] = None  # NVMe percentage
    available_spare_threshold: Optional[int] = None  # NVMe
    critical_warning: Optional[int] = None  # NVMe (0 = ok)
    media_errors: Optional[int] = None  # NVMe media and data integrity errors
    attributes: list[SmartAttribute] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    ai_explanation: Optional[str] = None

    # Battery-specific fields
    health_percent: Optional[float] = None  # remaining capacity vs design capacity
    cycle_count: Optional[int] = None
    charge_percent: Optional[int] = None  # current charge level
    battery_status: Optional[str] = None  # Charging / Discharging / Full / etc.
