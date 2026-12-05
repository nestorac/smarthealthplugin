"""Main entry point of the SmartHealth plugin."""

from smarthealth.analyzer import HealthAnalyzer
from smarthealth.collector import SmartCollector
from smarthealth.indicator import SmartIndicator
from smarthealth.models import HealthStatus


def main() -> None:
    """Run the plugin."""
    collector = SmartCollector()
    analyzer = HealthAnalyzer()
    indicator = SmartIndicator()

    # TODO: periodic collection + analysis + indicator update
    devices = collector.list_devices()
    worst = HealthStatus.GOOD

    for path in devices:
        health = collector.collect(path)
        if health is None:
            continue
        health = analyzer.analyze(health)
        # track worst status
        # ...

    indicator.update(worst.value)
    indicator.run()


if __name__ == "__main__":
    main()
