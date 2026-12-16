# Printer connections and firmware compatibility

Connection settings are saved in named local printer presets. The Connection
editor has the same save behavior in ordinary projects and assigned plates.
Its **Saved connection** chooser lists configured presets for the current
printer model and supported device-only records from older installations.
Choosing a connection restores its network settings and firmware dialect while
keeping the current bed, nozzle, and other slicing settings. **New connection**
clears its address and credentials and suggests an unused preset name.

## Saving and reconfiguration

OK saves the named printer preset, updates the selected saved device, and
persists the active preset selection. Cancel leaves presets and devices intact.
An address change preserves the saved device ID so existing plate references
remain valid. Other user presets sharing that model, agent, and address receive
the updated connection settings; their custom geometry and separate web URLs
remain intact. Unrelated printers are not rewritten.

Configured user presets and device-only connections are available in the same
chooser. HTTPS endpoints, proxy paths, API credentials, and printer-instance
ports survive saving and reopening. Generic hosts retain their explicit
firmware choice; vendor/plugin agents retain their own firmware contract.

Automatic restoration requires exactly one matching device when the selected
preset has no host. Plate Settings also selects a default destination only when
there is one match. With multiple matches, users choose the connection rather
than inheriting the first address in the saved list.

## Klipper profiles and the Neptune purge

Generic Klipper/Moonraker connections use the Klipper G-code dialect. Saving or
reusing a connection corrects a factory Marlin dialect; configured user presets
from older versions are migrated before startup selection. Factory profiles for
printers still running Marlin remain unchanged. The connection editor displays
G-code flavor, with Klipper selected automatically for generic Moonraker hosts.
Other backends expose the firmware choice explicitly.

For Neptune 3 Pro/Plus/Max profiles, migration also recognizes the exact shipped
100mm purge pattern that requests E30. When that would exceed Klipper's default
nozzle cross-section limit, it reduces extrusion in proportion to nozzle and
filament diameter. The stock 0.4mm nozzle and 1.75mm filament use E15, requesting
about 0.361mm² instead of 0.722mm², below the 0.640mm² default limit. Other custom
start scripts remain unchanged. Printer extrusion limits are not increased.

Slicing rejects a generic Klipper connection with an incompatible firmware
flavor or the known excessive Neptune purge. The error directs the user to save
Connection settings and slice again. The generated Klipper dialect uses native
object-exclusion commands rather than Marlin M486. This follows the
[Orca object-exclusion documentation](https://github.com/OrcaSlicer/OrcaSlicer_WIKI/blob/main/print_settings/others/others_settings_g_code_output.md)
and [Klipper extruder limits](https://www.klipper3d.org/Config_Reference.html#extruder).

Existing G-code files are not rewritten. They must be sliced again with the
corrected profile. The compatibility guard is not a universal validator for
custom macros or arbitrary third-party G-code. Native assigned-plate transport
accepts generic Moonraker destinations by backend capability, including Neptune
models, alongside the existing X400 and Snapmaker adapters.

## Device camera playback

Local HTTP, HTTPS, RTSP and snapshot camera playback follows the currently
selected physical printer when Device is visible. It does not require a plate
assignment. A stale device callback cannot start a different selected printer's
camera. Manual Stop remains in effect through subsequent status refreshes.

## Before reporting a connection problem

Record the printer model, firmware and connection type. Include whether the
problem occurs after switching plates, reopening a project or restarting
Kinship. Remove addresses, camera URLs, codes and credentials from screenshots
and logs. See [Contributing](../CONTRIBUTING.md).
