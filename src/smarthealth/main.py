"""Main entry point of the SmartHealth plugin."""

from smarthealth.analyzer import HealthAnalyzer
from smarthealth.battery import BatteryCollector
from smarthealth.collector import SmartCollector
from smarthealth.indicator import SmartIndicator
from smarthealth.models import HealthStatus


def main() -> None:
    """Run the plugin."""
    storage_collector = SmartCollector()
    battery_collector = BatteryCollector()
    analyzer = HealthAnalyzer()
    indicator = SmartIndicator()

    worst = HealthStatus.GOOD
    all_health = []

    # Storage devices
    for path in storage_collector.list_devices():
        health = storage_collector.collect(path)
        if health is None:
            continue
        health = analyzer.analyze(health)
        all_health.append(health)
        if health.status == HealthStatus.CRITICAL:
            worst = HealthStatus.CRITICAL
        elif health.status == HealthStatus.WARNING and worst != HealthStatus.CRITICAL:
            worst = HealthStatus.WARNING

    # Batteries
    for path in battery_collector.list_batteries():
        health = battery_collector.collect(path)
        if health is None:
            continue
        health = analyzer.analyze(health)
        all_health.append(health)
        if health.status == HealthStatus.CRITICAL:
            worst = HealthStatus.CRITICAL
        elif health.status == HealthStatus.WARNING and worst != HealthStatus.CRITICAL:
            worst = HealthStatus.WARNING

    # TODO: periodic collection + analysis + indicator update
    # For now, just set the indicator based on worst status
    indicator.update(worst.value)
    indicator.run()


if __name__ == "__main__":
    main()
