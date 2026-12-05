"""Status Notifier Item (AppIndicator) frontend."""

# This module will use PyGObject + AppIndicator3 or AyatanaAppIndicator3
# to show a tray icon whose color reflects the worst device status.


class SmartIndicator:
    """System tray indicator for SMART health."""

    def __init__(self):
        # TODO: initialize AppIndicator
        pass

    def update(self, worst_status: str) -> None:
        """Update the icon color according to status.

        Args:
            worst_status: "good", "warning", or "critical"
        """
        # TODO: change icon (green / orange / red)
        pass

    def run(self) -> None:
        """Start the indicator event loop."""
        # TODO: GLib.MainLoop().run()
        pass
