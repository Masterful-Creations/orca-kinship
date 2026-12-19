# Windows installer

## Verify the download

Download the installer and `SHA256SUMS.txt` from the
[release](https://github.com/Masterful-Creations/orca-kinship/releases).
The preview is unsigned. Windows may show an unknown-publisher warning.
In the download directory, compare the full hash with the line for the same
installer. If the values differ, stop and download a fresh copy.

```powershell
Get-FileHash -Algorithm SHA256 .\Orca-Kinship-2.5.4-preview.33-Windows-x64-Setup.exe
Get-Content .\SHA256SUMS.txt
```

## Install and update

Orca Kinship's per-user Windows x64 installer bundles the Release application,
printer resources, embedded Python, app-local Microsoft C++ runtimes, and the
Microsoft WebView2 bootstrapper. It requires Windows 10 or later. The bootstrapper
downloads WebView2 only when a runtime is missing.

Setup defaults to `%LOCALAPPDATA%\Programs\Orca Kinship`. Start menu shortcuts are
created automatically; the desktop shortcut is selected by default and optional.
Both open the native app directly, with the Kinship icon and no implicit project.
Settings use `%APPDATA%\OrcaKinship`, separately from stock OrcaSlicer. A first
installation uses Orca's ordinary printer setup. Personal printer connections and
credentials are never distributed in the installer.

Uninstall is available through Windows Installed apps and the Start menu. It
removes only packaged files and its own shortcuts, preserving user settings and
additional files placed in the installation folder.

## Upgrade and rollback

Close Kinship before updating. Keep the old installer and a separate copy of
`%APPDATA%\OrcaKinship`, including the queue, archived slices and history.
Treat backups as private because they may include credentials and designs.

When existing data is present, preview.33 Setup copies it to
`%LOCALAPPDATA%\OrcaKinship\Backups\setup-2.5.4-preview.33-<id>\data`
before replacing application files. Caches, logs, the Python directory and lock
files are excluded. If copying fails, Setup stops. This snapshot covers data only.
Setup prompts before a downgrade and refuses a silent downgrade.

Recording an inspection verdict writes queue format 5. Preview.32 and
preview.33 both support it. For rollback, first save a separate copy of the newer data.
Close Kinship, reinstall your previous version and restore its matching data
folder before opening it. Check actual printer jobs before resuming work.
An older snapshot may still list jobs that have already printed.

An upgrade from 2.5.3-preview.19 can leave four Python
cache files behind after uninstall. See [installer coverage](validation.md#windows-installer).

## Build an installer

Prepare the native dependencies as described in [building-native.md](building-native.md).
Packaging uses the [dedicated OrcaBuilds directory](building-native.md#windows-build-directory)
automatically, including with `-SkipBuild`.
Place portable [NSIS 3.13](https://nsis.sourceforge.io/Download) at
`dist/installer-tools/nsis-3.13/makensis.exe` and the official Microsoft-signed
[WebView2 Evergreen bootstrapper](https://go.microsoft.com/fwlink/p/?LinkId=2124703) at
`dist/installer-tools/MicrosoftEdgeWebview2Setup.exe`. The packaging script checks
its Authenticode publisher.

```powershell
./tools/Build-OrcaKinshipInstaller.ps1
# Reuse an already compiled production Release:
./tools/Build-OrcaKinshipInstaller.ps1 -SkipBuild
```

The builder refuses integration-test builds, audits the payload for known private
credentials and unrelated software, and writes SHA-256 manifests and
logs beneath `%USERPROFILE%/Documents/OrcaBuilds/orca-kinship-installers/<timestamp>`. The Python packager
also accepts `--output-dir`. This keeps the large payload off the workspace drive.
CMake supplies
the runtime install rules; NSIS supplies the installer UI and explicit uninstaller
file list. No build directories are referenced by installed shortcuts.

For an incremental local rebuild, the Python packager accepts `--output-dir` with
`--reuse-staging` to refresh an existing audited payload of the same version.
CMake updates changed runtime files, and the complete payload audit and installer
hash generation run again. The default still creates a fresh staging directory.

The version and channel come from `packaging/windows/release.json`. The same
metadata is packaged in `resources/kinship/build-info.json` and displayed in
the application title and About dialog. The current unified version is
`2.5.4-preview.33`.

## Check the package

With NSIS in the location above, run `python tools/test_windows_upgrade.py`.
It exercises the snapshot and downgrade rules on disposable data.

Use neutral paths for the application and dependencies. Either build under a
neutral account or keep all compiler inputs outside personal profile folders. In the example
below, set `$stage` to the folder containing `build-report.json`. Allow only a
neutral profile name if one was used.

```powershell
python tools/check_windows_build_paths.py "$stage/payload" --allow-profile Builder
```

Review every flagged file. Test setup and removal on a disposable Windows
installation with no existing Kinship installation or shortcuts. The following
test runs the actual installer and uninstaller.

```powershell
python tools/test_windows_installer.py "$stage/Orca-Kinship-2.5.4-preview.33-Windows-x64-Setup.exe"
```

Check the shortcut targets, embedded Python, normal launch and exit, then
verify that an upgrade preserves user presets and files. Distribute the
matching source ZIP and checksums with the installer.
