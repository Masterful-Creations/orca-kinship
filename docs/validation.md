# What was tested in 2.5.4-preview.22

This experimental preview targets Windows x64. The printer tests used local
simulators and disposable settings. They verify software behavior. Physical
prints, live printer connections and builds for macOS or Linux remain unverified
for this version.

## Application workflows

| Workflow | What the tests check |
| --- | --- |
| Startup | Start with a blank workspace or open an explicitly selected project. |
| Plate switching and dispatch | Restore printer settings after reopening, reject mismatches and handle busy printers using a simulated endpoint. |
| Four-printer project | Switch between a Thinker X400, Snapmaker U1, Centauri Carbon with Klipper and Elegoo Neptune 3 Max. Preserve geometry and tool assignments. |
| Setup and nozzles | Restore the saved printer after restart and keep compatible overrides when changing nozzles. |
| Project persistence | Check clean launch, save, reopen, unsaved edits and changes of plate. |
| Family View | Decode three test streams, refresh a snapshot-only camera and stop hidden previews. |
| Settings guide | Load all five goal catalogs without changing the source project. |
| Mesh optimization | Compare display-only and applied geometry, invalidate previews and exercise undo and redo. |
| Cut | Save and reopen plug, dowel, snap and threaded joints. |

All 13 workflows passed. The application tests use the same native code
as the preview with extra test controls. The shipping build excludes those
controls. See [how to run the tests](building-native.md#isolated-application-tests).

## Native and Python suites

All 2,905 selected native tests passed on an interactive Windows desktop.
The native run excludes the upstream `NotWorking` and `RequiresApp` groups.
A background VM session passed 2,904 cases. A dialog repaint check failed
there and passed three times with the same executable on a desktop.

All 19 Python tests passed with the native checkout present. Running the
tests from a source archive alone skips the comparison with the reconstructed
native catalog. [Build and test instructions](building-native.md#full-windows-regression-run)
cover the prerequisites.

## Windows installer

On Windows 11 we checked fresh installation, both shortcuts, same-version
reinstall, upgrade from 2.5.3-preview.19 and removal. All 18,909 installed files
matched their hashes. Settings, a custom preset and a user file survived.
Four cached Python modules from the old installer remained after upgrade
and removal. The uninstaller leaves files outside its manifest in place.

## Before printing

Use a copy of an important project. Check the selected printer, bed,
nozzle, tool mapping, firmware dialect and sliced output. Older slicers
may ignore the additional plate data. Report issues using the
[contribution guide](../CONTRIBUTING.md).
