# What was tested in 2.5.4-preview.32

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

## Windows installer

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
