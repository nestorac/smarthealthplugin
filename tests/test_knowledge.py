"""Tests for the local knowledge base."""

from pathlib import Path

from smarthealth.knowledge import KnowledgeBase
from smarthealth.models import DeviceHealth


def test_load_and_find(tmp_path: Path):
    sample = tmp_path / "devices.json"
    sample.write_text(
        """
        {
          "devices": [
            {
              "model": "Samsung SSD 980",
              "type": "nvme",
              "thresholds": {"percentage_used": {"warning": 70}}
            }
          ]
        }
        """
    )
    kb = KnowledgeBase(sample)
    entry = kb.find_device("Samsung SSD 980 PRO 1TB")
    assert entry is not None
    assert entry["model"] == "Samsung SSD 980"


def test_no_match():
    kb = KnowledgeBase(Path("/nonexistent.json"))
    assert kb.find_device("Unknown Drive") is None


def test_get_thresholds():
    kb = KnowledgeBase()
    health = DeviceHealth(device_path="/dev/nvme0n1", model="Samsung SSD 980 PRO")
    thresholds = kb.get_thresholds(health)
    # May or may not match depending on the bundled file; just check it doesn't crash
    assert thresholds is None or isinstance(thresholds, dict)
