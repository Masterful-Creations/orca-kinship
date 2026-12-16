# Project settings, plate overrides, and Family View

For example, use **Project** to change the infill across a set of parts.
Switch to **Plate** if the enclosure needs more infill than the badge.
**Review overrides** shows which settings on that plate differ from the project.

## How Kinship resolves a setting

Project choices apply across plates. Each plate retains its own
printer, material, and process baseline, plus explicit process exceptions. The
resolved configuration is baseline, then project choices, then plate overrides.
Existing object, modifier, and layer-range overrides retain their slicer precedence.

The process sidebar offers Project, Plate, and Objects. Project edits apply to
inheriting plates. Plate edits create exceptions. The process editor displays the
selected scope while the slicing bundle includes the plate's effective exceptions.
The Review overrides inspector lists explicit choices and supports restoring inheritance,
returning project choices to printer defaults, and applying a plate value to the
project. Setting tooltips identify the value's source.

Numeric, boolean, percentage, and enum process settings support shared ownership.
Tool assignments, per-tool arrays, scripts, profile identity, printer settings, and
material calibration retain their existing printer/plate ownership. Values without
an explicit project choice continue to follow each printer's baseline.

Printer assignment resolves a compatible baseline on a temporary bundle, reapplies
explicit choices, and validates the result before committing. Nozzle layer-height
limits are checked. Ordinary sidebar printer selection uses this controller for
assigned FFF plates. Physical destination changes preserve the slicing choices.

Version 3 plate metadata carries the resolved snapshot, baseline, plate overrides,
and project choices. Project choices repeat in each context so extracted plates
retain their intent; the loader checks consistency. Versions 1 and 2 remain readable
and keep their existing settings as baselines. Historical choices are not inferred.
Undo snapshots include the layers and reactivate the restored plate configuration.
New plates inherit the project without copying the source plate's exceptions;
duplicated plates retain their exceptions. Only changed effective configurations
are invalidated by scoped edits. Identical-context switches avoid the full preset
loader, while still refreshing process scope and physical destination.

## Family View

Family View is an on-demand native tab with one card per saved physical printer.
Supported local connections use independent Moonraker/Snapmaker adapters, including
the existing X400 Moonraker bridge. Each card shows printing state, current job,
progress, available remaining-time estimate, and telemetry age. Filters show all
printers, printing printers, or printers needing attention. Unsupported connection
types are labeled Monitoring unavailable.

Up to eight cameras show continuous MJPEG or RTSP video through independent native
players. The saved Live video / Snapshots selector switches the whole view. Cameras
without an advertised supported video stream keep their refreshing HTTP snapshots
and show that limitation. Stock U1 connections currently expose only still images;
the X400 advertises an MJPEG stream. WebRTC-only cameras require their dashboard.
Each adapter owns its camera lease; hiding the tab or filtering out a card stops
its video connection, snapshot requests, and lease renewal. No global camera-stop
command is sent. Telemetry continues independently of plate selection.
Status older than 15 seconds is labeled Offline / stale; decoded previews older
than 10 seconds are marked stale. Failed image decoding never refreshes the age of
the last good frame. Printer API credentials are only attached to same-origin
camera requests. Open printer dashboard uses the browser without changing the
active plate or selected Device printer.

Remaining time uses the active file's Moonraker metadata `estimated_time` minus
`print_stats.print_duration`. `total_duration` includes elapsed wall-clock time,
including warmup, and is not a planned duration. Missing slicer estimates fall back
to elapsed printing time divided by stable progress; startup values remain unknown.
Progress prefers the printer's `display_status.progress` over file byte position.
The card identifies the estimate's source. Metadata is cached per filename and
missing metadata is retried with backoff. These are estimates, not finish promises.
See the [Moonraker printer objects](https://moonraker.readthedocs.io/en/latest/printer_objects/)
and [file metadata API](https://moonraker.readthedocs.io/en/latest/external_api/file_manager/).

Use Family View to monitor jobs. For supported U1 controls, see the [Snapmaker guide](snapmaker-features.md).
