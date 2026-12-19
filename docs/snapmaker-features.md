# Snapmaker feature integration

Kinship keeps its OrcaSlicer 2.5.4 core and per-plate printer ownership. The
Snapmaker integration adds U1 operations to those existing workflows. It does
not replace Kinship's project, slicing or printer-selection architecture.

The comparison source is Snapmaker Orca **v2.4.1**, commit
[`bac6fd5c1e1c23ddf057cf6471ba4ed7ed621c4c`](https://github.com/Snapmaker/OrcaSlicer/tree/bac6fd5c1e1c23ddf057cf6471ba4ed7ed621c4c).
The firmware command reference is
[`Snapmaker/u1-klipper` at `7ac453b50fe6779b2ec0b759038a17da5e6d671d`](https://github.com/Snapmaker/u1-klipper/tree/7ac453b50fe6779b2ec0b759038a17da5e6d671d).
The HTTP start-response reference is
[`Snapmaker/u1-moonraker` at `ed7b3752a9a938c87ee086f3b7b21a9352a2a0c9`](https://github.com/Snapmaker/u1-moonraker/tree/ed7b3752a9a938c87ee086f3b7b21a9352a2a0c9).
These are pinned comparison points, rather than a promise to follow a moving
vendor branch automatically.

## U1 printing

For an assigned U1 plate, **Print plate** opens a native pre-print dialog with:

- The saved destination, loaded materials and colors for all four toolheads.
- A separate head choice for every filament actually used by the sliced plate.
- **Match loaded filaments**, which searches complete assignments by matching
  material and known nozzle size, then minimizing color differences across all
  used filaments without assigning one head twice.
- Bed leveling, extrusion flow calibration and timelapse choices, remembered per
  saved printer connection.
- Rejection of duplicate heads, empty slots and reported nozzle mismatches.
- A confirmation if material differs or a requested color is unknown or
  visibly different. Small color differences within 10 RGB distance units
  skip the extra color prompt. Confirm the loaded spools before starting.

Each queued job owns its connection, G-code, options and confirmed filament
snapshot. Switching to another plate cannot change a queued job. Immediately
before starting, Kinship checks readiness and re-reads the mapped physical
slots. Changed reported filament data, a rejected preference command,
cancellation or a busy printer prevents the start request. A refused start inside an HTTP success
response is reported as a failure. An uploaded file and already applied job
preferences can remain on the printer after a later-stage failure.

Readiness includes the U1 machine-state manager, as well as firmware and print
state. Calibration, filament handling and firmware updates are busy states even
when `print_stats` still reports standby. The parser accepts the firmware's
numeric state representation and the equivalent named idle state.

The firmware configuration uses `SET_PRINT_EXTRUDER_MAP`,
`SET_PRINT_USED_EXTRUDERS` and `SET_PRINT_PREFERENCES`. Only the used heads are
selected for flow calibration. The frozen job file also applies the selected
leveling and timelapse values to the two legacy start macros in the bundled U1
profile. The project and original sliced file retain their existing settings.

**Send** remains upload-only. It does not change the U1's preferences or start a
print. The software checks do not inspect the physical bed or establish print
quality.

## U1 device controls

The U1 card in **Family View** has a **U1 controls** button. It opens four-head
temperature/filament status, temperature setting, attach/park and load/unload
controls, plus exhaust and circulation fan controls for a connected top cover.

Command availability comes from the printer's G-code capability list. Feeder
channels come from its reported configuration, rather than assuming a physical
head-to-feeder wiring order. Top-cover fan controls require reported cover power.
Every command re-checks the U1's idle state before sending. Loading or unloading
can heat and move the printer. Opening or refreshing the dialog sends read-only
requests.

**Filament handling...** reads the printer's saved choices for automatic spool
refill, allowing different-color replacement spools, tangle detection and its
sensitivity, turning off the light after printing, and unloading selected
physical toolheads at print completion. Saving applies these choices to the
printer's future prints. Unsupported or incomplete reported settings disable
the editor; opening or cancelling it sends no command.

The existing Device tab continues to provide generic monitoring and print-job
controls. These new controls use the saved connection's authentication and CA
settings, without copying credentials into a project.

## Filaments and colors

The existing filament Sync workflow now reads U1 slots through the same bounded
parser as the print dialog. It preserves dual-color/gradient spool colors and
RGBA information, handles missing optional data, and fixes the manufacturer
preset color-distance initialization. Unknown material information is not
silently labeled PLA.

The color picker's **Snapmaker colors** palette includes 180 official solid
swatches and one supported gradient from Snapmaker's October 8, 2026 catalog.
Search includes material, product color name and SKU. Choosing a swatch changes
the displayed color; it does not select or validate a slicing material preset.
The seven segmented multi-color catalog entries are represented through the
existing filament Sync workflow; the picker does not convert them into gradients.

The mixed-filament editor supports four physical components. Four-component
mixes have editable percentage controls; adding and removing a component
rebalances the percentages. The preview, material table and percentage inputs share a consistent layout
across two-, three- and four-component modes. Gradient editing shows height-based
curves with guidance and hides fixed-ratio controls and recommendations. Four-component mixes use the base slicer's sublayer pipeline,
which emits physical tool changes rather than a virtual fifth tool.
With **Mixed color sublayer** disabled, the existing slicer distributes the
components across whole layers. Enabling it divides the selected layer height
between components, so the process needs appropriate physical sublayer heights
for the printer and material. The four-color slicing test uses a 0.4 mm layer
split into four 0.1 mm sublayers; it does not validate every U1 process preset.

Automatic color recipes can also recommend four loaded physical colors when
that improves on the existing one-, two- or three-color result. The search uses
the existing color model and candidate limits, restricts mixes to compatible
material families, and checks four-color ratios in 5% steps with at least 20%
of each component. It is a bounded extension of Kinship's existing matching,
not the vendor's complete batch color-matching or Full Spectrum engine.

## Feature comparison

| Snapmaker feature group | Kinship coverage |
| --- | --- |
| U1 profiles, four tools, per-plate dispatch and camera | Existing Kinship behavior |
| Loaded filament sync, material/color matching and multi-color spools | Existing Sync workflow with U1 parsing and matching fixes in Kinship |
| Assigned-plate filament mapping, leveling, flow calibration and timelapse | Native pre-print dialog |
| Four-head status, temperature, attach/park, load/unload | Family View U1 controls in Kinship |
| Optional top-cover exhaust/circulation fans | Capability-gated U1 controls in Kinship |
| Automatic spool refill, tangle detection and end-of-print unloading/light | Printer-backed filament-handling settings in U1 controls |
| Official filament color catalog | Supported swatches. segmented spools retained by Sync |
| Mixed filaments, sublayers, custom gradients and painting | Existing Orca 2.5.4 pipeline, extended with four-component editing and physical-color recipe search |
| Full Spectrum advanced cadence, pointillism, Local-Z dithering and vendor batch color matching | Separate slicing-engine and import work remains |
| Surface Color Stitch and vendor-specific painted-region behavior | Separate slicing/painting integration remains |
| High-flow hotend typing, per-tool flow grouping and newer vendor process profiles | Separate config/profile migration and slicing validation remain |
| Snapmaker account, Space, cloud relay and cloud media workflows | Not bundled or integrated by this local U1 port |
| Legacy Snapmaker-specific machine workflows beyond the U1 adapter | Require their own transport and hardware validation |

## Validation limits

The [Windows preview tests](validation.md) use simulated endpoints to exercise
mapping, pre-print options and dispatch. Confirm the physical tool, filament
and printer state before starting a job. An earlier U1 print on tool 4 does
not verify this release on hardware.
