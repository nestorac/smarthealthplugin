# Design document

## Overview
Desktop plugin (Status Notifier Item) that monitors health of storage devices (HDD, SSD, NVMe) and other components, using a primarily deterministic analysis with optional AI assistance.

The project is split into two main parts:

- **Client**: the desktop indicator (tray icon + menu). Runs on the user's machine, collects SMART data and applies local rules.
- **Server**: maintains and enriches a knowledge base of devices and thresholds, optionally using AI. Provides a simple API and downloadable database files.

## Privacy principles (core requirement)

Privacy is the most important design constraint of this project.

- **Zero network by default.** The client never opens a connection to any server unless the user has explicitly enabled it.
- **Database download is opt-in.** The knowledge base is only downloaded when the user requests it or enables an “auto-update” option.
- **SMART data is never sent automatically.** Transmission happens only after an explicit user confirmation, and only when the local analysis (rules + downloaded database) cannot produce a conclusive result.
- **Strict anonymization.** Before any data leaves the machine the following are removed:
  - Serial number
  - WWN / unique device identifiers
  - Hostname
  - Any other field that could identify the user or the machine
- Only the minimal set of fields required for diagnosis is transmitted (model, device type, relevant SMART attributes, temperature, etc.).

### Typical user flow when diagnosis is inconclusive

1. The client analyses the drive with local rules and the knowledge base (if present).
2. If the result is “unknown” or “inconclusive”, it shows a message such as:  
   *“I could not determine the health of this drive with the available information. Would you like to send the anonymized SMART parameters to the server for a second opinion?”*
3. Only if the user clicks “Yes” is a minimal anonymized payload built and sent.
4. The server response is shown to the user and may optionally be cached locally so the same model is not queried again.

## Desktop integration (client)
- Status Notifier Item / AppIndicator for broad compatibility.
- Icon in the panel/tray.
- Menu with summary and details.
- Optional detailed window.

## SMART data collection
- Primary tool: `smartctl` from smartmontools (supports ATA/SATA and NVMe, JSON output available).
- Optional: `nvme-cli` for extra NVMe details.
- Privileges: PolicyKit policy so the client can read SMART data without full root.

## Battery health collection
Battery status is collected locally from the Linux kernel sysfs interface (`/sys/class/power_supply/*/`).

Key metrics:
- Health percentage: remaining full capacity (`energy_full` or `charge_full`) relative to design capacity (`energy_full_design` or `charge_full_design`).
- Cycle count when exposed by the driver.
- Current charge percentage and status (Charging / Discharging / Full).

No external tools or network access are required. Analysis applies deterministic thresholds (capacity below 70% → warning, below 50% → critical; elevated cycle counts similarly).

## Analysis strategy
1. Detect device type (HDD / SATA SSD / NVMe / Battery) and model.
2. Overall health status from `smartctl -H` (storage) or capacity percentage (battery).
3. Deterministic rules on well-known critical attributes (local defaults).
4. Consult the device knowledge base (local cache or remote) for model-specific thresholds.
5. AI layer only for ambiguous/vendor-specific attributes or complex interpretations, requiring explicit user permission.

## Device knowledge base
See `docs/database-format.md` for the JSON schema.

The client can:
- Use a bundled or downloaded JSON file for offline operation.
- Query the server when it encounters an unknown model or attribute (with user consent).

## Icon states
- **Green**: Normal (no critical attributes, low wear, no warnings, battery capacity healthy).
- **Orange**: Attention (moderate wear, non-zero but stable minor attributes, temperature high but acceptable, battery capacity reduced).
- **Red**: Critical (failing attributes, high wear, Critical Warning, growing error counts, FAILED overall status, battery capacity critically low).

Gradual mode (optional): interpolate color based on a continuous health score (0-100).

## Repository structure
Currently everything lives in a single repository (monorepo). This keeps coordination simple while the client and server are still evolving together.

Later, if the server becomes a standalone service with its own release cycle, it can be extracted into a separate repository. Shared data models can be published as a small Python package if needed.

## Next steps
- Implement the client-side knowledge base loader.
- Define the minimal server API.
- Add a sample database JSON.
- Implement the anonymization and explicit-consent flow.
