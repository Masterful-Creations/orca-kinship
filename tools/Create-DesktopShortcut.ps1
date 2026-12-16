param(
    [string]$ExecutablePath = (Join-Path $env:LOCALAPPDATA 'Programs/Orca Kinship/orca-kinship.exe')
)

$ErrorActionPreference = 'Stop'
$kinshipDirectory = Split-Path $ExecutablePath -Parent
$kinshipIcon = Join-Path $kinshipDirectory 'OrcaKinship.ico'
foreach ($kinshipRequired in @($ExecutablePath, $kinshipIcon)) {
    if (!(Test-Path -LiteralPath $kinshipRequired -PathType Leaf)) {
        throw "Required Kinship file is missing: $kinshipRequired"
    }
}

$kinshipDesktop = [Environment]::GetFolderPath('DesktopDirectory')
if (!$kinshipDesktop) { throw 'Windows did not return a desktop folder.' }
$kinshipShortcutPath = Join-Path $kinshipDesktop 'Orca Kinship.lnk'
$kinshipShell = New-Object -ComObject WScript.Shell
$kinshipShortcut = $kinshipShell.CreateShortcut($kinshipShortcutPath)
# Launch the GUI directly: no command window and no implicit project argument.
$kinshipShortcut.TargetPath = (Resolve-Path -LiteralPath $ExecutablePath).Path
$kinshipShortcut.Arguments = ''
$kinshipShortcut.WorkingDirectory = $kinshipDirectory
$kinshipShortcut.IconLocation = "$kinshipIcon,0"
$kinshipShortcut.Description = 'Orca Kinship - project settings, Family View and suggestions'
$kinshipShortcut.WindowStyle = 1
$kinshipShortcut.Save()
Write-Output $kinshipShortcutPath
