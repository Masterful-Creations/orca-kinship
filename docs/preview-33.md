# Orca Kinship 2.5.4-preview.33

**Windows x64 prerelease · Cloud preset recovery**

Signing in switches Kinship from local presets to your account's presets.
Previously, if OrcaCloud already had any presets, Kinship skipped migration.
You can now bring over missing presets individually, even if you already
sync other printers.

## Sync local presets

1. Sign in to your OrcaCloud account. On Windows, open the menu immediately
   to the right of **File** and choose **Sync Presets**.
2. After Kinship retrieves your cloud presets, **Sync local presets** lists
   missing printer, filament and process presets from the local default folder.
   Check only the ones you want to upload. If you saved a custom nozzle and a
   process for it, select both entries.
3. Click **OK**. After the upload finishes, choose **Sync Presets** again to
   refresh your account. Select the matching printer and nozzle to see
   compatible processes.

Kinship also offers the review automatically once per account when it finds
missing presets. **Cancel** leaves them local. You can reopen the review with
**Sync Presets**. If nothing is missing, the review stays closed.

The review keeps local originals and skips names already in your account.
To keep two versions with the same name, save one under a different name
before syncing. If a preset depends on a missing parent, add that parent
first and repeat the review. Later edits to the account copy follow your
usual sync settings. Local originals remain separate.

This preview also applies the initial cloud list before uploading new presets.
That prevents an older list from making a newly uploaded preset disappear
on startup.

## Before upgrading

Close Kinship and back up `%APPDATA%\OrcaKinship`. Keep the previous installer.
Download the Windows x64 installer and `SHA256SUMS.txt` from this release.
The installer is unsigned. Compare its SHA-256 hash with the matching entry
before running it. The source ZIP includes the patch and pinned OrcaSlicer
revision. Personal profiles are not bundled.

See the [upgrade and rollback guide](https://github.com/Masterful-Creations/orca-kinship/blob/v2.5.4-preview.33/docs/windows-installer.md)
and [test coverage](https://github.com/Masterful-Creations/orca-kinship/blob/v2.5.4-preview.33/docs/validation.md).
When [reporting a problem](https://github.com/Masterful-Creations/orca-kinship/issues),
omit account details, printer addresses and private configuration files.
