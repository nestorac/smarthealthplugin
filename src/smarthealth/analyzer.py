"""Deterministic health analysis engine."""

from smarthealth.models import DeviceHealth, HealthStatus


class HealthAnalyzer:
    """Analyzes DeviceHealth and assigns a status (green/orange/red)."""

    def analyze(self, health: DeviceHealth) -> DeviceHealth:
        """Apply rules and return updated health with status and notes."""
        notes: list[str] = []

        # Overall health from drive
        if health.overall_passed is False:
            health.status = HealthStatus.CRITICAL
            notes.append("Drive reports overall health FAILED")
            health.notes = notes
            return health

        # NVMe specific
        if health.device_type == "nvme":
            return self._analyze_nvme(health, notes)

        # ATA / SATA (HDD or SSD)
        return self._analyze_ata(health, notes)

    def _analyze_nvme(self, health: DeviceHealth, notes: list[str]) -> DeviceHealth:
        """Analyze NVMe SMART log."""
        # TODO: implement rules based on:
        # - critical_warning != 0 → CRITICAL
        # - percentage_used high → WARNING / CRITICAL
        # - available_spare low → WARNING / CRITICAL
        # - media errors > 0 → WARNING / CRITICAL
        # - temperature
        health.status = HealthStatus.GOOD
        health.notes = notes
        return health

    def _analyze_ata(self, health: DeviceHealth, notes: list[str]) -> DeviceHealth:
        """Analyze ATA/SATA SMART attributes."""
        # TODO: implement rules based on critical attributes:
        # ID 5  Reallocated_Sector_Ct
        # ID 197 Current_Pending_Sector
        # ID 198 Offline_Uncorrectable
        # ID 187 Reported_Uncorrect
        # Wear indicators (vendor specific)
        # Temperature
        health.status = HealthStatus.GOOD
        health.notes = notes
        return health
