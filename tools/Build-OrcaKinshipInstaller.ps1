param(
    [switch]$SkipBuild,
    [string]$BuildRoot,
    [int]$Jobs = 3
)
$ErrorActionPreference = 'Stop'
& "$PSScriptRoot/Invoke-OrcaBuildEnvironment.ps1" -BuildRoot $BuildRoot -Action {
    param($BuildRoot)

    if (!$SkipBuild) {
        & "$PSScriptRoot/Build-OrcaKinship.ps1" -Phase App -BuildRoot $BuildRoot -Jobs $Jobs
        if ($LASTEXITCODE) { throw 'Release build failed.' }
    }
    $installerVswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
    $installerCmake = & $installerVswhere -latest -products '*' -find 'Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe' | Select-Object -First 1
    if (!$installerCmake) { throw 'Visual Studio CMake is required.' }
    python "$PSScriptRoot/build_windows_installer.py" --cmake $installerCmake --build-dir (Join-Path $BuildRoot 'app')
    if ($LASTEXITCODE) { throw 'Installer packaging failed. See the installer artifact directory printed above.' }
}
