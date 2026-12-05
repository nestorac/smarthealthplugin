# Design document

## Overview
Desktop plugin (Status Notifier Item) that monitors health of storage devices (HDD, SSD, NVMe) and other components, using a primarily deterministic analysis with optional AI assistance.

The project is split into two main parts:

- **Client**: the desktop indicator (tray icon + menu). Runs on the user's machine, collects SMART data and applies local rules.
- **Server**: maintains and enriches a knowledge base of devices and thresholds, optionally using AI. Provides a simple API and downloadable database files.

## Desktop integration (client)
- Status Notifier Item / AppIndicator for broad compatibility.
- Icon in the panel/tray.
- Menu with summary and details.
- Optional detailed window.

## SMART data collection
- Primary tool: `smartctl` from smartmontools (supports ATA/SATA and NVMe, JSON output available).
- Optional: `nvme-cli` for extra NVMe details.
- Privileges: PolicyKit policy so the client can read SMART data without full root.

## Analysis strategy
1. Detect device type (HDD / SATA SSD / NVMe) and model.
2. Overall health status from `smartctl -H`.
3. Deterministic rules on well-known critical attributes (local defaults).
4. Consult the device knowledge base (local cache or remote) for model-specific thresholds.
5. AI layer only for ambiguous/vendor-specific attributes or complex interpretations, requiring explicit user permission.

## Device knowledge base
See `docs/database-format.md` for the JSON schema.

The client can:
- Use a bundled or downloaded JSON file for offline operation.
- Query the server when it encounters an unknown model or attribute (with user consent).

## Icon states
- **Green**: Normal (no critical attributes, low wear, no warnings).
- **Orange**: Attention (moderate wear, non-zero but stable minor attributes, temperature high but acceptable).
- **Red**: Critical (failing attributes, high wear, Critical Warning, growing error counts, FAILED overall status).

Gradual mode (optional): interpolate color based on a continuous health score (0-100).

## Repository structure
Currently everything lives in a single repository (monorepo). This keeps coordination simple while the client and server are still evolving together.

Later, if the server becomes a standalone service with its own release cycle, it can be extracted into a separate repository. Shared data models can be published as a small Python package if needed.

## Next steps
- Implement the client-side knowledge base loader.
- Define the minimal server API.
- Add a sample database JSON.
