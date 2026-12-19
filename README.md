# Orca Kinship

<p align="center">
  <img src="assets/branding/orca-kinship-logo.png" alt="Orca Kinship · Masterful Creations STEAM Academy" width="240">
</p>

**Different printers. One pod.** Orca Kinship is an independent fork of
[OrcaSlicer 2.5.4](https://github.com/OrcaSlicer/OrcaSlicer/releases/tag/v2.5.4)
that lets you save a different printer setup for every plate in one 3MF.

Imagine printing a large enclosure on a Thinker X400 and a four-color badge
on a Snapmaker U1. Click the enclosure plate and you get the X400's 400 mm bed
and single tool. Click the badge and the U1's 270 mm bed, four tools and filament
assignments return. Save the project, reopen it tomorrow, and both setups are
still there.

**2.5.4-preview.33 · Experimental Windows x64 preview** · [Try it](#try-the-windows-preview) · [Build from source](docs/building-native.md) · [Test coverage](#validation-and-current-limits)

**New in [preview.33](docs/preview-33.md)** · Choose which local printer,
filament and process presets to add to an existing OrcaCloud account.
[Back up your settings before upgrading](docs/windows-installer.md#upgrade-and-rollback).

## What Kinship adds to OrcaSlicer 2.5.4

OrcaSlicer already lets you set options such as bed type and print sequence per
plate. Kinship also remembers which printer profile to slice with and which
physical machine should receive each plate.

| If you want to… | What Kinship adds |
| --- | --- |
| Use several printers in one project | **Slicing printer profile** chooses the slicing profile for each plate. **Send to printer** picks the physical machine separately. Device and the camera follow that choice. |
| Change one plate without disturbing the others | Share process settings across the project, then keep [plate-specific overrides](docs/project-settings-family-view.md). Review the actual nozzle and layer heights before slicing. |
| Check on several prints at once | [Family View](docs/project-settings-family-view.md#family-view) shows printer status, remaining time and live video or snapshots side by side on supported printers. |
| Plan the next shift | [Queue sliced plates](docs/project-settings-family-view.md#persistent-print-queues), compare estimated finish times and schedule compatible printers. You confirm every start. |
| Print a batch | Track requested quantities, inspect each run and retry rejected plates. Review material estimates, costs and maintenance reminders. |
| Reuse a successful slice | Search the [print library](docs/project-settings-family-view.md#print-library-and-reprints) by tag, material or result. **Queue reprint** makes an independent copy. |
| Match a Snapmaker U1 job to loaded spools | [U1 pre-print checks](docs/snapmaker-features.md) match filaments to the four heads by material, nozzle size and color. Review mismatches before printing. |

### Even if you use one printer

| Task | What Kinship adds |
| --- | --- |
| [Salvage a failed print](docs/print-tools.md#recover-a-failed-print) | Pick the last good layer in Preview. Create a separate plate with just the missing portion to print and join to the piece you saved. The original model stays intact. |
| [Fit hardware or join parts](docs/print-tools.md#screw-holes-and-connectors) | Preview editable screw holes, insert pockets and nut traps. Add printed threaded connectors with separate pitch and clearance controls in Cut. |
| [Work with dense models](docs/mesh-optimization.md) | Protect sharp edges while smoothing or simplifying a mesh. Choose **Use for display only** to keep the full geometry for slicing. |
| [Choose a starting profile](docs/community-recommendations.md) | Browse five project goals in **Settings guide** and compare community settings, printer setups, reported results and sources. |
| [Experiment with overhangs](docs/print-tools.md#experimental-wave-overhangs) | Enable wave toolpaths and inspect them in neon green in Preview. This option is experimental and off by default. |

## Try the Windows preview

1. Download the Windows x64 installer and `SHA256SUMS.txt` from
   [the preview.33 release](https://github.com/Masterful-Creations/orca-kinship/releases/tag/v2.5.4-preview.33).
   The installer is unsigned. [Compare the checksum](docs/windows-installer.md#verify-the-download)
   before running it.
2. Back up your presets and use a copy of an existing project. Kinship installs
   alongside OrcaSlicer and uses its own settings in `%APPDATA%\OrcaKinship`.
   Earlier Kinship previews share this folder.
3. In **Plate setup**, choose a slicing profile for the first plate. Set its
   nozzle, filaments and process. Select a second plate and choose another
   profile. Switch back and check **Used for slicing**.
4. Save as 3MF and reopen it to check both setups. You can slice and export
   without connecting a printer.

Choose a physical destination separately under **Send to printer**. Check the
destination and sliced output before sending. **Send** uploads a file.
**Print** asks for confirmation before starting a job.

## Guides

- [Recover missing local presets after signing in to OrcaCloud](docs/preview-33.md#sync-local-presets)
- [Share settings between plates and monitor printers in Family View](docs/project-settings-family-view.md)
- [Save a printer connection and check firmware compatibility](docs/printer-connection-parity.md)
- [Set up the Snapmaker U1 and match loaded filaments](docs/snapmaker-features.md)
- [Compare community profiles and print reports](docs/community-recommendations.md)
- [Edit a mesh](docs/mesh-optimization.md) or [fit hardware and recover a print](docs/print-tools.md)

## Validation and current limits

Preview.33 focuses on preset recovery and Windows upgrades. Earlier printer
tests used simulators. We have not verified live printer operation or
physical prints for this version. Older slicers may
ignore plate-specific data. Keep the original project when trying Kinship.
See [test coverage and limitations](docs/validation.md) for the models,
workflows and installer checks.

## Build and contribute

The [Windows build guide](docs/building-native.md) explains how to apply
[Kinship's patch](native/patches/orca-kinship.patch) to the pinned OrcaSlicer
revision and run the tests. See [how plate settings work](docs/project-settings-family-view.md)
for the data model, [sample projects](examples/README.md) for test data and
[Contributing](CONTRIBUTING.md) for bug reports and patches.

## Credits and license

Orca Kinship is an independent, experimental fork of [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer).
Thank you to the OrcaSlicer contributors and the communities behind Bambu Studio,
PrusaSlicer and Slic3r for the work this project builds on.

I maintain Kinship at [Masterful Creations STEAM Academy](https://github.com/Masterful-Creations).
My contribution is bringing these ideas and tools together so I can use different
printers in one project. PrusaSlicer's per-bed workflow inspired the way Kinship
handles plates. The [third-party credits](THIRD_PARTY.md) trace the work behind
the U1 integration, printer profiles and experimental wave overhangs.

— [@mmalpartida](https://github.com/mmalpartida)

OrcaSlicer 2.5.4 also includes two fixes for preserving a saved printer's model on
[reconnect](https://github.com/OrcaSlicer/OrcaSlicer/pull/17969) and
[restart](https://github.com/OrcaSlicer/OrcaSlicer/pull/18132).
See the [upstream contribution plan](CONTRIBUTING.md#project-direction-and-upstream-plan).

Orca Kinship is distributed under the [GNU AGPL v3](LICENSE).
See the [project notices](NOTICE.md) for attribution and licensing details.
Existing upstream notices remain in place.
