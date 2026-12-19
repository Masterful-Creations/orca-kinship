# Orca Kinship 2.5.4-preview.32

**Multi-printer management for Windows x64** · Experimental prerelease based on OrcaSlicer 2.5.4

Slice a plate once, queue copies on compatible printers and keep track of which
parts passed inspection. In **Family View**, choose **Queue active plate**.
Check the timeline, then use **Start next** when the bed is clear. Search the
Library for a successful slice and select **Queue reprint** to make another copy.
Every start still requires your confirmation.

## Changes since the public preview.22

| Preview | What changed |
| --- | --- |
| .23 | Family View 2.0 adds full-panel feeds with optional overlays and per-printer queues that survive a restart. |
| .24 | Smart scheduling suggests compatible printers. The farm timeline shows estimated starts and finishes. |
| .25 | Review print history, enable desktop alerts and export results as CSV. |
| .26 | Set batch quantities, inspect finished runs and retry rejected plates. |
| .27 | Check printer readiness, match loaded materials, estimate remaining filament and prepare batches across printers. No spool scale is required. |
| .28 | Save sliced plates in a searchable library with tags, favorites, revisions and one-click queueing for reprints. |
| .29 | Estimate operating costs and profit. Review the cost of failed attempts alongside good parts. |
| .30 | Track printer use, set maintenance reminders and record service history. |
| .31 | Optional Camera Watch flags sustained changes in visible feeds for human review. |
| .32 | Direct and queued starts share readiness, nozzle and bed checks. Rejecting and replacing a plate keeps both costs and avoids counting a second sale. Confirmed failures free reserved material. Uncertain starts stay available for review. |

Preview.32 also keeps camera warnings visible across tab changes, preserves
compatible inherited plate settings when changing nozzles, reduces unnecessary
U1 color warnings and warns about scaled screw holes. You can opt into monitoring
at startup and individually confirm removal of eligible completed uploads from
a printer. Check the printer itself before retrying an uncertain start.

## Before upgrading

1. Download the Windows x64 Setup file and `SHA256SUMS.txt` from this release.
   The installer is unsigned. Compare its full SHA-256 hash before running it.
   The matching source ZIP includes the pinned upstream revision and patch.
2. Close Kinship. Keep your old installer and a private copy of
   `%APPDATA%\OrcaKinship`. Setup also snapshots existing data under
   `%LOCALAPPDATA%\OrcaKinship\Backups`. Keep original 3MF projects separately.
3. Recording an inspection verdict upgrades the queue to format 5. For rollback,
   restore the matching data backup with the earlier app. Reconcile waiting
   jobs with the physical printers before starting anything.

## Test scope and feedback

The farm checks used simulated printers, loopback transfers and synthetic
camera images. Physical prints and real-world failure detection remain
unverified for this version. Supervise prints and inspect the bed, nozzle,
material and mapping. Camera Watch can miss failures or raise false alarms.
Cost, filament and completion figures are estimates.

Read the [Family View guide](https://github.com/Masterful-Creations/orca-kinship/blob/v2.5.4-preview.32/docs/project-settings-family-view.md),
[upgrade guide](https://github.com/Masterful-Creations/orca-kinship/blob/v2.5.4-preview.32/docs/windows-installer.md)
and [test coverage](https://github.com/Masterful-Creations/orca-kinship/blob/v2.5.4-preview.32/docs/validation.md).
When [reporting an issue](https://github.com/Masterful-Creations/orca-kinship/issues),
include the printer model, firmware, connection type and steps to reproduce.
Remove private files, addresses and access codes first.
