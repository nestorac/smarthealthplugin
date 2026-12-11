"""Deterministic health analysis engine."""

from smarthealth.models import DeviceHealth, DeviceType, HealthStatus


class HealthAnalyzer:
    """Analyzes DeviceHealth and assigns a status (green/orange/red)."""

    # Thresholds (can be made configurable later)
    NVME_PERCENTAGE_CRITICAL = 95
    NVME_PERCENTAGE_WARNING = 70
    TEMP_CRITICAL = 75
    TEMP_WARNING = 65
    CRITICAL_ATA_IDS = {5, 187, 197, 198}  # Reallocated, Reported_Uncorrect, Pending, Offline_Uncorrectable

    # Battery thresholds
    BATTERY_HEALTH_CRITICAL = 50.0
    BATTERY_HEALTH_WARNING = 70.0
    BATTERY_CYCLES_WARNING = 500
    BATTERY_CYCLES_CRITICAL = 1000

    def analyze(self, health: DeviceHealth) -> DeviceHealth:
        """Apply rules and return updated health with status and notes."""
        notes: list[str] = []
        status = HealthStatus.GOOD

        # Overall health from drive
        if health.overall_passed is False:
            health.status = HealthStatus.CRITICAL
            notes.append("Drive reports overall health FAILED")
            health.notes = notes
            return health

        # Temperature check (applies to all)
        if health.temperature_c is not None:
            if health.temperature_c >= self.TEMP_CRITICAL:
                notes.append(f"Temperature very high: {health.temperature_c}°C")
                health.status = HealthStatus.CRITICAL
                health.notes = notes
                return health
            if health.temperature_c >= self.TEMP_WARNING:
                notes.append(f"Temperature elevated: {health.temperature_c}°C")
                status = HealthStatus.WARNING

        # Battery specific
        if health.device_type == DeviceType.BATTERY:
            return self._analyze_battery(health, notes, status)

        # NVMe specific
        if health.device_type == DeviceType.NVME:
            return self._analyze_nvme(health, notes, status)

        # ATA / SATA (HDD or SSD)
        return self._analyze_ata(health, notes, status)

    def _analyze_battery(self, health: DeviceHealth, notes: list[str], status: HealthStatus) -> DeviceHealth:
        """Analyze battery capacity and cycle count."""
        if health.health_percent is not None:
            if health.health_percent < self.BATTERY_HEALTH_CRITICAL:
                notes.append(
                    f"Battery capacity critically low: {health.health_percent}% of design capacity"
                )
                status = HealthStatus.CRITICAL
            elif health.health_percent < self.BATTERY_HEALTH_WARNING:
                notes.append(
                    f"Battery capacity reduced: {health.health_percent}% of design capacity"
                )
                if status != HealthStatus.CRITICAL:
                    status = HealthStatus.WARNING

        if health.cycle_count is not None:
            if health.cycle_count >= self.BATTERY_CYCLES_CRITICAL:
                notes.append(f"High cycle count: {health.cycle_count}")
                status = HealthStatus.CRITICAL
            elif health.cycle_count >= self.BATTERY_CYCLES_WARNING:
                notes.append(f"Elevated cycle count: {health.cycle_count}")
                if status != HealthStatus.CRITICAL:
                    status = HealthStatus.WARNING

        if health.battery_status:
            notes.append(f"Status: {health.battery_status}")
        if health.charge_percent is not None:
            notes.append(f"Current charge: {health.charge_percent}%")

        health.status = status
        health.notes = notes
        return health

    def _analyze_nvme(self, health: DeviceHealth, notes: list[str], status: HealthStatus) -> DeviceHealth:
        """Analyze NVMe SMART log."""
        if health.critical_warning is not None and health.critical_warning != 0:
            notes.append(f"Critical Warning set: {health.critical_warning}")
            status = HealthStatus.CRITICAL

        if health.available_spare is not None and health.available_spare_threshold is not None:
            if health.available_spare < health.available_spare_threshold:
                notes.append(
                    f"Available Spare ({health.available_spare}%) below threshold "
                    f"({health.available_spare_threshold}%)"
                )
                status = HealthStatus.CRITICAL
            elif health.available_spare <= health.available_spare_threshold + 10:
                notes.append(
                    f"Available Spare low: {health.available_spare}% "
                    f"(threshold {health.available_spare_threshold}%)"
                )
                if status != HealthStatus.CRITICAL:
                    status = HealthStatus.WARNING

        if health.percentage_used is not None:
            if health.percentage_used >= self.NVME_PERCENTAGE_CRITICAL:
                notes.append(f"Percentage Used very high: {health.percentage_used}%")
                status = HealthStatus.CRITICAL
            elif health.percentage_used >= self.NVME_PERCENTAGE_WARNING:
                notes.append(f"Percentage Used elevated: {health.percentage_used}%")
                if status != HealthStatus.CRITICAL:
                    status = HealthStatus.WARNING

        if health.media_errors is not None and health.media_errors > 0:
            notes.append(f"Media and Data Integrity Errors: {health.media_errors}")
            if status != HealthStatus.CRITICAL:
                status = HealthStatus.WARNING

        health.status = status
        health.notes = notes
        return health

    def _analyze_ata(self, health: DeviceHealth, notes: list[str], status: HealthStatus) -> DeviceHealth:
        """Analyze ATA/SATA SMART attributes."""
        for attr in health.attributes:
            # Critical attributes failing now
            if attr.id in self.CRITICAL_ATA_IDS and attr.when_failed == "FAILING_NOW":
                notes.append(f"Attribute {attr.id} ({attr.name}) is FAILING_NOW")
                status = HealthStatus.CRITICAL

            # Non-zero raw values on critical attributes
            if attr.id in self.CRITICAL_ATA_IDS and attr.raw_value and attr.raw_value > 0:
                notes.append(
                    f"Attribute {attr.id} ({attr.name}) has raw value {attr.raw_value}"
                )
                if status != HealthStatus.CRITICAL:
                    status = HealthStatus.WARNING

            # Simple wear indicators (normalized value low)
            # Common wear IDs: 177, 202, 230, 233, 169, etc.
            wear_ids = {169, 177, 202, 230, 231, 233}
            if attr.id in wear_ids and attr.value is not None and attr.value < 30:
                notes.append(f"Wear indicator {attr.id} ({attr.name}) low: {attr.value}")
                if status != HealthStatus.CRITICAL:
                    status = HealthStatus.WARNING

        health.status = status
        health.notes = notes
        return health
