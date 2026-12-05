# Device knowledge base format

The knowledge base is a simple JSON file that the client can load locally or download from the server.

## Schema

```json
{
  "version": "2026-12-05",
  "devices": [
    {
      "model": "Samsung SSD 980 PRO",
      "type": "nvme",
      "notes": "Consumer NVMe SSD",
      "thresholds": {
        "percentage_used": { "warning": 70, "critical": 95 },
        "temperature_c": { "warning": 65, "critical": 75 },
        "available_spare": { "warning_margin": 10 }
      },
      "attributes": {
        "5": { "name": "Reallocated_Sector_Ct", "warning_raw": 1, "critical_raw": 10 },
        "177": { "name": "Wear_Leveling_Count", "warning_value": 30, "critical_value": 10 }
      }
    }
  ]
}
```

## Fields

- `version`: date or semantic version of the database.
- `devices`: array of known models.
  - `model`: string used for matching (exact or partial).
  - `type`: `hdd`, `ssd_sata` or `nvme`.
  - `notes`: optional human-readable comment.
  - `thresholds`: overrides for common metrics.
  - `attributes`: per-SMART-attribute thresholds (keyed by attribute ID as string).

## Matching

The client looks for the best match by model name. If several entries match, the most specific one is preferred. Unknown models fall back to the generic rules in the analyzer.

## Evolution

New fields can be added without breaking older clients. The server is responsible for generating and validating new entries (optionally with AI assistance) before publishing an updated JSON.
