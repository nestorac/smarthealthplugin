This plugin allows to see health status of HDD, SSD, NVMe, CPU, GPU and batteries (capacity degradation, cycle count)... temperature, errors.

It is a desktop plugin, for several desktops (KDE, Gnome, Cinnamon, MATE...).

## Privacy first

By default the program sends **absolutely no information** to any server.

Network access (downloading the device database or asking for a second opinion) only happens when the user explicitly chooses it. Any data that is sent is strictly anonymized: serial numbers, WWN and any identifying information are removed before transmission.

See `DESIGN.md` for the full privacy principles.

## Design decisions

### Desktop integration
Multi-desktop approach using **Status Notifier Item** (SNI / AppIndicator / Ayatana AppIndicator). This provides a panel/tray icon and menu that works on:

- KDE Plasma (native)
- Cinnamon (good native support)
- MATE (with indicator applet)
- GNOME (with the AppIndicator and KStatusNotifierItem Support extension)
- Other environments that support indicators

### SMART and battery analysis
A deterministic algorithm covers the common cases (critical attributes, wear indicators, Critical Warning on NVMe, battery capacity vs design, cycle counts, trends). AI is used only for difficult or poorly documented cases, and only with explicit user permission.

Battery health is read locally from `/sys/class/power_supply` (energy_full / energy_full_design or charge equivalents, cycle_count, status). No external dependencies required.

### Icon
Default: traffic-light style with three colors (green / orange / red) for immediate readability.
Optional: gradual color transition from green to red via orange for more nuance.

It uses AI to understand the parameters given by the devices (only when needed and permitted).
