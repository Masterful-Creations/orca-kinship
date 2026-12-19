# Project settings, plate overrides, and Family View

Project choices express intent shared by all plates. Each plate retains its own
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
retain their intent. The loader checks consistency. Versions 1 and 2 remain readable
and keep their existing settings as baselines. Historical choices are not inferred.
Undo snapshots include the layers and reactivate the restored plate configuration.
New plates inherit the project without copying the source plate's exceptions. Duplicated plates retain their exceptions. Only changed effective configurations
are invalidated by scoped edits. Identical-context switches avoid the full preset
loader, while still refreshing process scope and physical destination.

Changing to a compatible nozzle preserves inherited layer heights when possible.
Review new overrides before applying a change. If a project value is incompatible
with a plate, check the named plate before choosing whether to update just the
compatible plates.

## Family View

Use the [queue](#persistent-print-queues) and [timeline](#farm-timeline-and-smart-scheduling)
to plan starts. Check [materials](#materials-and-readiness) before scheduling
a [batch](#batch-production). Review [history and alerts](#print-history-and-notifications),
[Camera Watch](#camera-watch) and [maintenance](#preventive-maintenance) to spot
problems. Find a [saved slice](#print-library-and-reprints) or compare
[production costs](#production-analytics) after printing.

Family View opens on demand by default and shows one card per saved printer.
Supported local connections use independent Moonraker/Snapmaker adapters, including
the existing X400 Moonraker bridge. Each card shows printing state, current job,
progress, available remaining-time estimate, and telemetry age. Filters show all
printers, printing printers, printers needing attention, or printers with queued jobs. Unsupported connection
types are labeled Monitoring unavailable.

Up to eight cameras show continuous MJPEG or RTSP video through independent native
players. The saved Live video / Snapshots selector switches the whole view. Cameras
without an advertised supported video stream keep their refreshing HTTP snapshots
and show that limitation. Stock U1 connections currently expose only still images. The X400 advertises an MJPEG stream. WebRTC-only cameras require their dashboard.
Each adapter owns its camera lease. Hiding the tab or filtering out a card stops
its video connection, snapshot requests, and lease renewal. No global camera-stop
command is sent. Telemetry continues independently of plate selection.
Status older than 15 seconds is labeled Offline / stale. Decoded previews older
than 10 seconds are marked stale. Failed image decoding never refreshes the age of
the last good frame. Printer API credentials are only attached to same-origin
camera requests. Open printer dashboard uses the browser without changing the
active plate or selected Device printer.

Remaining time uses the active file's Moonraker metadata `estimated_time` minus
`print_stats.print_duration`. `total_duration` includes elapsed wall-clock time,
including warmup, and is not a planned duration. Missing slicer estimates fall back
to elapsed printing time divided by stable progress. Startup values remain unknown.
Progress prefers the printer's `display_status.progress` over file byte position.
The card identifies the estimate's source. Metadata is cached per filename and
missing metadata is retried with backoff. These are estimates, not finish promises.
See the [Moonraker printer objects](https://moonraker.readthedocs.io/en/latest/printer_objects/)
and [file metadata API](https://moonraker.readthedocs.io/en/latest/external_api/file_manager/).

Video and snapshots fill their panels. **Fit** shows the entire camera frame
when the panel and camera have different proportions. **Fill** centers the
image and crops the edges. **Expand** focuses on one camera and **All printers**
restores the previous filter. Use **Hide controls** on one feed or **Hide all
controls** in the toolbar for an unobstructed view. **Show controls** restores
the overlay without restarting the stream. **Manage** reveals temperature
history, printer actions and the queue above the progress bar.
The orange line shows nozzle temperature and the teal line shows bed temperature.
For a running or paused job, **Pause**, **Resume** and **Cancel print** ask
for confirmation. Check the live status after sending a command. Controls
are unavailable when status is stale. Opening the tab only monitors printers.

## Persistent print queues

1. Select a plate, assign its printer profile and physical destination in
   Plate Settings, and slice it. The supported connections are Moonraker,
   the legacy X400 connection and Snapmaker U1.
2. In **Family View**, select **Queue active plate** and give the job a
   recognizable name. The queue keeps a local copy of this slice. Later
   edits to the plate do not change the copy. Queue another copy for a repeat.
3. Open **Manage** on the printer card and pick a job. **Up** and **Down** change its priority.
   **Move to** or dragging **Drag job** to a printer card offers destinations
   with the same model and connection type. Check the physical nozzle and
   material. A different model or nozzle requires slicing the original plate
   again. **Remove** deletes the queued copy and leaves the project untouched.
4. Select the first job on a ready printer and choose **Start next**. Check
   the saved material and nozzle requirements, confirm U1 tool assignments
   when applicable, and confirm that the bed is clear. Kinship cannot inspect
   the bed. Every print requires this step, even after an earlier print finishes.
5. Use **Ctrl+J** for transfer progress and cancellation. Printer acceptance
   removes the queued copy. The live printer card then tracks actual progress.
   If a transfer fails, is cancelled, or is interrupted by a restart, check
   the printer and its history before retrying. A lost reply can mean the
   print already started. No job retries automatically.

The queue lives under the active Kinship data folder in `family-queue`.
Its manifest stores job names, printer identifiers, model, filament details,
order, attempt state and a SHA-256 checksum for each saved G-code file.
The queue uses the current saved connection at dispatch and keeps API keys out
of the manifest. Treat saved slices as private project data. One Kinship
instance at a time manages a queue. If a printer was removed, move or remove
its waiting jobs. If a slice is missing or changed, remove it and slice again.
The original **Send** and **Print** actions remain available independently.

## Farm timeline and smart scheduling

Open **Family View → Farm timeline**. A teal bar shows the time left on a
running print. Blue bars show pending jobs in order. Select a bar or use the
job list below the timeline to see its duration and earliest estimated finish.
Times use the local clock and assume someone clears the bed and confirms each
start immediately. A pause, missing estimate, outdated status or unconfirmed
start can put jobs on hold. Amber jobs have no reliable finish time.

1. Slice a plate with a profile and send target. **Queue plate to shared**
   keeps its model and connection type while leaving the printer undecided.
   **Unassign** returns a waiting job to this shared queue.
2. For one job, **Assign best** uses the earliest estimated finish. Drag a
   job to a different row or choose **Move** to override the recommendation.
   Manual moves append to the destination queue. Confirm the physical nozzle
   and material before printing. Changing models requires a new slice.
3. For multiple jobs, **Optimize schedule** previews changes in purple.
   Kinship places longer jobs first using each compatible printer's current
   workload. It compares that plan with filling only the unassigned jobs
   and keeps existing assignments on ties. This heuristic can miss the
   shortest possible schedule. Printers with unreliable availability and
   jobs needing review stay out of automatic balancing.
4. **Apply schedule** saves the new assignments together. **Discard preview**
   or **Camera grid** leaves the current assignments in place. If changing
   printer status invalidates a proposal, optimize again.
5. Return to **Camera grid → Manage → Start next** to check the printer
   and confirm bed clearance. Scheduling never uploads or starts a job.

New jobs store the slicer's normal-mode duration rounded up to a minute.
For a preview.23 job, use **Set time** to enter an estimate in minutes.
The first queue edit saves the version 2 manifest. Keep a backup of the
original queue if you plan to return to preview.23.

## Print history and notifications

Open **Family View** to start monitoring. To start automatically next time,
enable **History & alerts → Alerts → Monitor at startup**. Starting a plate
directly also opens the farm services for nozzle checks and history.
Monitoring continues on other tabs until Kinship closes. Cameras only run
on visible feeds.

**Remove printer copy** is available on completed Kinship starts with a
recorded upload checksum, up to 32 MiB. Check the selected file and confirm
the removal. Kinship downloads the printer copy for a byte-count and SHA-256
check, queries the [printer queue](https://moonraker.readthedocs.io/en/latest/external_api/job_queue/)
and live state, then requests [file deletion](https://moonraker.readthedocs.io/en/latest/external_api/file_manager/)
only on an idle printer with an empty queue. Missing queue support, busy
machines and differing files block cleanup. Avoid starting jobs elsewhere
during cleanup. Local archives and print records stay in place.

- **Sync recent jobs** requests up to 100 recent jobs from each supported
  saved printer with a [Moonraker history service](https://moonraker.readthedocs.io/en/latest/external_api/history/).
  This is a read-only operation. Imports are silent. Repeated syncs use the
  printer identity, job ID and start time to recognize existing records.
  Live records are matched to imports by file, printer, outcome and nearby
  timestamps. Large clock differences may leave a duplicate.
- **All printers**, **All outcomes**, date range and search narrow the list.
  Counts, print time and filament totals reflect the displayed jobs and
  available measurements. Time excludes pauses when the printer reports
  active print seconds. Filament is the reported extrusion length, independent
  of a spool scale. The material appears when available from the queue or
  printer. Missing measurements are shown as a dash.
- **Edit note** or double-click a job to record the cause of a failure or
  what worked. **Export CSV** saves the filtered rows, including notes,
  local times, duration in seconds and filament in millimetres.
- **Alerts** shows recent events. Desktop pop-ups default to completions
  and attention events such as pauses, cancellations, failures or lost
  connections during a print. Starts, resumes and bed cooldown are optional.
  A cooldown alert requires an observed completion above the threshold and
  a later bed reading at or below it. The default threshold is 35 °C.
  **Test alert** requests a single sample regardless of the desktop switch.
  Windows notification settings may suppress pop-ups. **Mark all read**
  clears the unread count and keeps the events.

An accepted upload alone never counts as a finished print. Kinship uses
observed printer transitions. A connection loss leaves the outcome open.
A run that disappears without a final state is marked unconfirmed.
If the app missed the end of a print, try **Sync recent jobs**. Printers
without a history service can only contribute directly observed activity.
Scheduling and print-start confirmations remain independent.

The active data folder's `family-history/history.json` keeps up to 5,000
print records, 200 alerts and 500 recent queued filename mappings. It
contains local printer names, identifiers, filenames and notes. Treat
exports as private. History keeps no copy of the print file. Only one
instance can update the same history at once.

The design draws on [OrcaSlicer users' pause, completion and cooldown requests](https://www.reddit.com/r/OrcaSlicer/comments/1mda5ac/),
[print tracking and failure notes](https://www.reddit.com/r/3Dprinting/comments/1q7lu6l/do_you_track_filament_failed_prints_and/)
and a [multi-printer CSV export request](https://github.com/mainsail-crew/mainsail/issues/404).

## Print library and reprints

Open **Family View → Library** to reuse sliced plates without reopening
their projects. A library entry keeps G-code and the plate's printer model,
connection type, materials, tool requirements, estimates and piece count.
Keep your project separately for design edits and slicing for another model.

1. Choose **Active sliced plate** after slicing a plate with a supported
   printer and send target, or select a waiting job from the source list.
   **Save to library** makes an independent local copy. Saving a queued job
   leaves it in place. A batch contributes one source per saved plate.
2. **Auto-archive accepted queue starts** is enabled by default. It saves a
   copy when a printer accepts a start from the Family View queue. Turn the
   checkbox off to keep only manual saves for future work. Accepted starts
   count as completed only after matching print history arrives. Direct sends
   outside the queue and earlier history imports do not provide local G-code.
3. Select a row, edit its name, tags or notes, and optionally mark it as
   a favorite. Choose **Save edits** before switching rows. Search combines
   words across names, tags, notes, printer names, models, material, color,
   presets, dates, filenames, results and slice IDs. Use **Completed prints**
   to find slices with a recorded success. **Most completed** sorts by the
   number of matching successful prints still present in local history.
4. Check the printer selector, then choose **Queue reprint** once per copy.
   The original target is preselected when available. Choose a different
   compatible printer or use the shared queue for later scheduling. Each
   reprint gets its own queue ID, material checks and G-code copy. Reprints
   from batch runs are independent of the original order. For quantities,
   choose **Batches → Print library** and review the preparation list.
5. **History & alerts → Queue reprint** uses the original printer and falls
   back to the shared queue if that target is gone. The action requires an
   exact local archive link by printer identity and uploaded filename.
   A disabled button means Kinship cannot locate a matching saved slice.
   **Camera grid → Manage → Start next** still requires confirmation,
   including bed clearance and a fresh U1 mapping check where applicable.

The local archive lives under `%APPDATA%/OrcaKinship/family-library` on
Windows. Treat it as private project data and include it in your backups.
Identical G-code shares one file. Different G-code with the same name has
a separate slice ID. Kinship verifies the copied bytes against the saved
SHA-256 before publishing a reprint to the queue. **Remove** deletes the
entry and releases its files when no other entry uses them. It preserves
queued copies and print history. Use **Remove** to manage storage manually.

This workflow addresses requests for [reprints directly from history](https://github.com/bambulab/BambuStudio/issues/5889),
[tags and search for repeat production](https://www.reddit.com/r/3DPrintFarms/comments/1r1toap/i_built_stl_shelf_to_get_my_stl3mf_library_under/)
and [keeping sliced revisions with their results](https://www.reddit.com/r/selfhosted/comments/1xiupy6/im_building_printstash_to_keep_3d_models_sliced/).

## Production analytics

Open **Family View → Analytics**. The report uses a snapshot of retained
History when opened. Sync recent jobs in History before opening Analytics
to include imported prints. Use the printer and date filters to compare
machines over the last 7, 30 or 90 days or all retained history. Date
filters use the end time, falling back to the start time.

Enter your own rates in one currency and choose **Save rates**. Use
**All printers** for farm defaults, then select individual printers to
override them. **Use defaults** removes the selected printer's override.
Changing rates recalculates historical estimates. Select a successful
print and use **Save sale** for individual pricing. Zero is a valid sale.
Clearing and saving restores the default sale for that run.

- For completed prints with a saved estimate, **Slice** uses the total of
  each physical tool's grams times its price per kilogram divided by 1,000.
  **Per metre** uses reported extrusion and the current rate for other runs.
  Check that slicer and farm prices use the same currency.
- Power is print hours times average watts divided by 1,000 times the
  electricity rate per kWh. Include depreciation or labor in hourly overhead
  as appropriate. Idle electricity, taxes and other expenses are not measured.
- A batch verdict takes precedence over the printer's result. Rejected
  plates contribute costs and earn no sale. Retrying or closing a batch
  preserves decisions and a replacement has its own result. Analytics CSV
  includes both the effective outcome and the original printer result.
- Missing rates, print time or both length and applicable slice cost leave
  a row unpriced. Known hours and outcomes still count.
  **Export CSV** writes the filtered estimate and raw usage columns.

The local rates and sale overrides live in `family-history/rates.json`.
This design follows [print shop feedback about separating running costs
from lost sales on failures](https://www.reddit.com/r/3DprintEntrepreneurs/comments/1t816bl/what_does_a_failed_print_actually_cost_your_shop/).

## Preventive maintenance

Open **Family View → Health** and select a printer. Enter a service task
and at least one interval in print hours, metres of filament or days.
Choose intervals suited to that printer. Tasks start now by default.
**Include history** counts retained runs for usage limits when the last
service date is unknown. After recording service you can add a day limit.

The earliest threshold controls the reminder. At 80% the task shows
**Due soon**. At 100% the printer appears under **Needs attention** and
Kinship sends one service reminder through History & alerts. Desktop
notifications respect the existing problem notification preference.
Reminders are advisory and do not block scheduling. Use **Refresh** to
update usage while the page is open. The service log retains notes even
if a reminder is removed. **Record service** starts a new interval for
only that task. Calendar days are elapsed 24-hour periods.

Usage comes from retained jobs ending after the last service, including
unsuccessful prints. Sync History regularly. Missing readings or truncated
history can undercount usage. Check rows marked **Partial** against the
printer. Kinship does not diagnose component wear. The local task list
and service log live in `family-history/maintenance.json`. The intervals
follow [KlipperMaintenance's three common reminder types](https://github.com/3dcoded/KlipperMaintenance).

## Camera watch

In Family View choose **AI standard** or **AI sensitive** beside Live
video. It starts off and remembers your preference. The feature uses
visible printing feeds in both live and snapshot modes while Family View
is open. Opening another page, filtering out a feed or switching tabs
stops analysis on that feed. Use **AI watch off** to clear the learned
examples. No frames are uploaded or written to disk by the detector.

A per-camera nearest-neighbor model learns normal local edge textures
from eight new frames, sampled at least three seconds apart. Use steady
lighting and a fixed view of the bed. A persistent increase in fine,
multi-directional texture in one area can trigger a **Check print**
warning. Look in History & alerts for the printer, job and rough image
region. Desktop notifications follow the existing problem preference.
Sensitivity lowers the required change. Repeated warnings are suppressed
until ten clean samples. Returning to the same run and source within two
minutes preserves the baseline across hidden views. Longer gaps and source
changes restart learning. A warning stays in **Needs attention** for the run
until you reset the watch. Switching jobs clears the previous run’s model.

This experimental detector is for human review. It can miss failures,
particularly those already present during learning, and may flag infill,
moving tools or reflections. Low contrast, tiny feeds or widespread scene
changes limit detection. It does not certify a good print or control
the printer. Community reports of [missed camera detections](https://www.reddit.com/r/3Dprinting/comments/1qrqdxl/octoeverywhere_ai_detection_misses_a_lot/)
are one reason to keep confirmation with the operator.

## Materials and readiness

Open **Family View → Materials**. Select a row to edit a printer or toolhead.
**Back** returns to the camera grid, timeline or batch you were working on.

1. Review the source column. A Snapmaker U1 reports four heads when live
   readings are available. Other supported printers have one manual slot.
   Live values take precedence. A change in reported color or material hides
   the old estimate. A replacement of the same type and color is indistinguishable,
   so enter its balance yourself.
2. For a manual slot enter the material (for example PLA), color (for example
   `#FFFFFF`) and installed nozzle diameter in millimeters. Link an exact
   saved filament preset if needed. This adds a scheduling requirement and
   leaves the sliced file and printer settings unchanged. An old slice may
   need to be sliced again to carry its preset and per-tool weights.
3. Optionally enter **Est. grams**. Start with the nominal net weight for
   a new spool, or your best estimate for a partial spool. **Save slot**
   applies the entry. **Clear** forgets its manual setup and weight.
   The balance belongs to that printer slot. Enter it again when moving a
   spool between printers. No scale is required.
4. For automatic recommendations, turn on **Prefer loaded filament**, choose
   a maximum wait and select **Save scheduling rules**. Defaults are off and
   48 hours. A zero wait disables priority protection. Open **Farm timeline →
   Optimize schedule**, inspect the proposed order and select **Apply schedule**.
   Compatible jobs can move ahead of those waiting for a change. Older
   assigned jobs get priority after the limit. Kinship never starts a print
   from the scheduler.

The timeline and camera grid distinguish material matches, missing setup
data, low estimates, color or material changes and nozzle mismatches. A
matching job still needs a bed check. A known nozzle mismatch blocks both direct and queued starts. A paused, failed or disconnected printer needs attention.
Manual values can become stale. Always check the physical printer.

The **Batches** preparation list groups piece counts by plate, printer and
required action. It accounts for the queued demand ahead of the batch.
Balanced routing prefers loaded matches when enabled. Other runs can still
be staged for later preparation. Assigned mode keeps original printers.
Shared runs need a printer before the material check can be made.

Kinship uses sliced volume and density for each tool and records the chosen
U1 head mapping. For tracked jobs started from Family View, planning reserves
the expected grams at dispatch. The balance changes once a matching completion
appears in print history or a batch run is manually verified. Sync recent
jobs if Kinship was closed. Failed and cancelled prints can consume some
filament. Correct the remaining estimate manually for those prints, purges
or work started elsewhere. A changed balance replaces outstanding estimates
for the slot. Unknown weights do not guarantee enough material.

If an upload fails before Kinship sends a start request, its reservation
is released. After an uncertain start, check the printer before repeating
or removing the job. Use **Materials → Review reservations** to reconcile
individual uploads that no longer have a queue or batch row.

Saved material settings use queue manifest version 4. Older queue manifests
remain readable. Back up your current queue before downgrading to preview.26.
That version cannot open a version 4 queue.

Community requests include [prioritizing loaded jobs with a wait limit](https://github.com/maziggy/bambuddy/issues/3587),
[linking exact presets to slots](https://github.com/OrcaSlicer/OrcaSlicer/issues/16961)
and [estimating remaining filament](https://github.com/OrcaSlicer/OrcaSlicer/issues/1923).

## Batch production

For 20 identical clips on a plate that holds four, set **Pieces / run** to 4
and **Runs** to 5. If the same order needs two boxes, give the box plate its
own run count. Each run prints one whole frozen plate. Changing the piece count
only changes the production tally. For a partial final plate, prepare and slice
that layout separately.

1. Assign printer profiles and compatible send targets in Plate Settings, then
   slice the plates. Open **Family View → Batches**. Choose **New batch** if
   another batch is already open.
2. Enter an order name and choose **Sliced project plates** or **Existing queue
   jobs**. Only ready, assigned slices or ordinary waiting jobs appear.
   Existing single jobs stay queued separately. Set unwanted rows to zero.
   Check piece counts, especially for assemblies and older jobs. Kinship starts
   from the number of printable instances when available and otherwise uses
   one. A batch can contain up to 500 runs.
3. **Balance selected printers** appends each run to the earliest available
   compatible queue, including time left on current prints. Uncheck printers
   you do not want used. Held queues and missing time estimates prevent
   automatic allocation. **Use assigned printers** keeps the original targets.
   **Leave in shared queue** defers assignment to the Farm timeline. Assigned
   and balanced runs keep their printer selection during future optimization.
4. Review the split and estimates, then choose **Queue batch**. Machine time
   is the sum of all plate runs. Finish time reflects parallel work and assumes
   immediate bed clearance. Estimated grams and material cost use the slice's
   volumes, filament densities and price per kilogram in your profile's currency.
   Missing data can leave an estimate unavailable. These are original-plan
   estimates and exclude retries.
5. Return to **Camera grid → Manage → Start next**. Check the bed, nozzle,
   material and any U1 mapping before each start. Queuing a batch sends no
   printer commands.
6. Reopen **Batches** to see results. A start acceptance waits for a matching
   device and uploaded filename in print history. Use **History & alerts →
   Sync recent jobs** if Kinship missed a finish. **Verify result** lets you
   accept or reject a full run after inspecting it. Leave a running or
   uncertain job alone. Printer completion counts all its pieces until
   rejected. **Requeue failed** repeats failed and rejected runs only.
   **Requeue selected** can also restore a cancelled or removed run.
   Retrying keeps the original order quantity and repeats the entire plate.

The local queue retains a verified G-code snapshot per batch source, even
after a print is accepted. **Close batch** removes waiting runs and releases
the saved copies after confirmation. It preserves print history and cannot
stop a physical print. Resolve outstanding starts first. A queue with batches
uses manifest version 3 unless material settings require version 4. A recorded
inspection verdict uses version 5 so it survives retries and closed batches.
Before rolling back to preview.31 or earlier, restore that version’s matching
data backup. A newer queue format cannot be opened by an older build.

These choices reflect requests for [a single slice on selected printers](https://github.com/OrcaSlicer/OrcaSlicer/discussions/1101),
[per-plate quantities and batch progress](https://github.com/maziggy/bambuddy/issues/342)
and [retrying unsuccessful runs](https://github.com/bambulab/BambuStudio/issues/2485).
