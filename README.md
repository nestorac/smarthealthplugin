This plugin allows to see health status of HDD, SSD, NVMe, CPU, GPU... temperature, errors.

It is a desktop plugin, for several desktops (KDE, Gnome, Cinnamon, MATE...).

## Design decisions

### Desktop integration
Multi-desktop approach using **Status Notifier Item** (SNI / AppIndicator / Ayatana AppIndicator). This provides a panel/tray icon and menu that works on:

- KDE Plasma (native)
- Cinnamon (good native support)
- MATE (with indicator applet)
- GNOME (with the AppIndicator and KStatusNotifierItem Support extension)
- Other environments that support indicators

### SMART analysis
A deterministic algorithm covers the common cases (critical attributes, wear indicators, Critical Warning on NVMe, trends). AI is used only for difficult or poorly documented cases, and only with explicit user permission. Data is not particularly sensitive.

### Icon
Default: traffic-light style with three colors (green / orange / red) for immediate readability.
Optional: gradual color transition from green to red via orange for more nuance.

It uses AI to understand the parameters given by the devices (only when needed and permitted).
