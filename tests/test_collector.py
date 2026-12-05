"""Tests for the SMART collector JSON parser."""

from smarthealth.collector import SmartCollector
from smarthealth.models import DeviceType


def test_parse_nvme_json():
    json_data = """
    {
      "device": {"type": "nvme", "protocol": "NVMe"},
      "model_name": "Samsung SSD 980",
      "serial_number": "S123456",
      "smart_status": {"passed": true},
      "nvme_smart_health_information_log": {
        "critical_warning": 0,
        "temperature": 42,
        "available_spare": 100,
        "available_spare_threshold": 10,
        "percentage_used": 15,
        "power_on_hours": 1200,
        "media_errors": 0
      }
    }
    """
    collector = SmartCollector()
    health = collector.parse_json(json_data, "/dev/nvme0n1")

    assert health is not None
    assert health.device_type == DeviceType.NVME
    assert health.model == "Samsung SSD 980"
    assert health.temperature_c == 42
    assert health.percentage_used == 15
    assert health.critical_warning == 0
    assert health.overall_passed is True


def test_parse_ata_json():
    json_data = """
    {
      "device": {"type": "ata"},
      "model_name": "Seagate Barracuda",
      "serial_number": "Z987654",
      "rotation_rate": 7200,
      "smart_status": {"passed": true},
      "ata_smart_attributes": {
        "table": [
          {
            "id": 5,
            "name": "Reallocated_Sector_Ct",
            "value": 100,
            "worst": 100,
            "thresh": 10,
            "raw": {"value": 0, "string": "0"},
            "when_failed": "-"
          },
          {
            "id": 194,
            "name": "Temperature_Celsius",
            "value": 50,
            "raw": {"value": 36, "string": "36"}
          }
        ]
      }
    }
    """
    collector = SmartCollector()
    health = collector.parse_json(json_data, "/dev/sda")

    assert health is not None
    assert health.device_type == DeviceType.HDD
    assert health.model == "Seagate Barracuda"
    assert health.temperature_c == 36
    assert len(health.attributes) == 2
    assert health.attributes[0].id == 5
    assert health.attributes[0].raw_value == 0
