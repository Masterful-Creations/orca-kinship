# What was tested

## 2.5.4-preview.33

The native preset tests use temporary folders and a simulated account.
They check that the review skips existing names and pending deletions.
An X400 fixture checks that a local 1 mm nozzle preset keeps its original
file and queues one new account copy when the first cloud list arrives.
See [how to run the preset tests](building-native.md#preset-sync-tests).

During development, a custom printer and its matching process were each
uploaded to OrcaCloud and retrieved again. That live check preceded the
change to apply the initial cloud list before uploading. The automated
tests run offline.

The 19 Python tests passed. Disposable Windows installer tests covered an
upgrade from preview.32, a blocked downgrade and a failed backup.

## Earlier coverage from 2.5.4-preview.32

The Windows x64 development build passed 927 checks using isolated settings.
The native application tests include extra test controls that are disabled in
the shipping build. Counts refer to checks within workflows.

| Workflow | Checks | Coverage |
| --- | ---: | --- |
| Family View | 201 | Simulated printers and a confirmed loopback start, queues, history, batches, reprints, estimates, maintenance, camera warnings and cleanup safeguards |
| Nozzle switching | 195 | Inherited and explicit dimensions, switching, saving and reopening |
| Plate workflows | 483 | Editing, persistence, dispatch to simulated endpoints, refusal and confirmation |
| Threaded connectors | 48 | Cutting, undo, redo, saving and reopening |

Three focused native suites passed 409 assertions covering mixed filament,
plate printer context and Snapmaker printing. The screw-hole geometry checks
covered 49 cutters. The Python suite passed 19 tests with native sources
present. See [test instructions](building-native.md#isolated-application-tests).

### Windows installer

Setup tests use a disposable profile to check the backup, silent downgrade
refusal and stopping when the backup fails. A local upgrade from preview.31
preserved settings and user profiles. The installed app opened an isolated
blank project, loaded its bundled runtime and closed cleanly.

## Limits

The printer fixtures use local simulators. Camera Watch tests use synthetic
frames. These checks cannot establish real-world detection accuracy, physical
thread fit or successful live printing. Mixed-filament and U1 mapping tests
cover separate software paths. Verify the mapping on your machine. Printer
cleanup was tested with simulated files only. No macOS or Linux build was
qualified for this preview.

Use copies of important projects. Older slicers may ignore plate-specific
data. See the [rollback instructions](windows-installer.md#upgrade-and-rollback)
and [contribution guide](../CONTRIBUTING.md).
