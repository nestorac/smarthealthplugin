# Design document

## Overview
Desktop plugin (Status Notifier Item) that monitors health of storage devices (HDD, SSD, NVMe) and other components, using a primarily deterministic analysis with optional AI assistance.

## Desktop integration
- Status Notifier Item / AppIndicator for broad compatibility.
- Icon in the panel/tray.
- Menu with summary and details.
- Optional detailed window.

## SMART data collection
- Primary tool: `smartctl` from smartmontools (supports ATA/SATA and NVMe, JSON output available).
- Optional: `nvme-cli` for extra NVMe details.

## Analysis strategy
1. Detect device type (HDD / SATA SSD / NVMe) and model.
2. Overall health status from `smartctl -H`.
3. Deterministic rules on well-known critical attributes:
   - HDD: Reallocated Sector Count (5), Current Pending Sector (197), Offline Uncorrectable (198), Reported Uncorrectable Errors (187), Spin Retry Count (10), temperature.
   - SATA SSD: vendor-specific wear indicators + reallocated sectors and program/erase failures.
   - NVMe: Critical Warning, Percentage Used, Available Spare vs Threshold, Media and Data Integrity Errors, temperature.
4. Track historical values to detect trends (rising error counts are more concerning than stable non-zero values).
5. AI layer only for ambiguous/vendor-specific attributes or complex interpretations, requiring explicit user permission.

## Icon states
- **Green**: Normal (no critical attributes, low wear, no warnings).
- **Orange**: Attention (moderate wear, non-zero but stable minor attributes, temperature high but acceptable).
- **Red**: Critical (failing attributes, high wear, Critical Warning, growing error counts, FAILED overall status).

Gradual mode (optional): interpolate color based on a continuous health score (0-100).

## Next steps
- Choose implementation language (Python recommended for rapid prototyping and parsing).
- Scaffold project structure.
- Implement data collector and basic rules engine.
- Design the SNI frontend.
