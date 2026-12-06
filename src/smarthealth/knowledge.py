"""Local knowledge base loader for device-specific thresholds.

By default this module only reads local files. No network access is performed.
"""

import json
from pathlib import Path
from typing import Optional

from smarthealth.models import DeviceHealth


class KnowledgeBase:
    """Loads and queries the device knowledge base."""

    def __init__(self, path: Optional[Path] = None):
        self.path = path or self._default_path()
        self.data: dict = {"devices": []}
        self.load()

    @staticmethod
    def _default_path() -> Path:
        # Prefer system location, fall back to project data/
        system = Path("/usr/share/smarthealthplugin/devices.json")
        if system.exists():
            return system
        return Path(__file__).parent.parent.parent / "data" / "devices.json"

    def load(self) -> None:
        """Load the JSON file if it exists."""
        if not self.path.exists():
            return
        try:
            with self.path.open(encoding="utf-8") as f:
                self.data = json.load(f)
        except (json.JSONDecodeError, OSError):
            self.data = {"devices": []}

    def find_device(self, model: Optional[str]) -> Optional[dict]:
        """Return the best matching device entry or None."""
        if not model:
            return None
        model_lower = model.lower()
        best = None
        best_len = 0
        for entry in self.data.get("devices", []):
            entry_model = entry.get("model", "").lower()
            if entry_model and entry_model in model_lower:
                if len(entry_model) > best_len:
                    best = entry
                    best_len = len(entry_model)
        return best

    def apply_to(self, health: DeviceHealth) -> DeviceHealth:
        """Attach matching thresholds to the health object (non-destructive)."""
        entry = self.find_device(health.model)
        if entry:
            # Store the matched entry so the analyzer can use it
            health.knowledge = entry  # type: ignore[attr-defined]
        return health
