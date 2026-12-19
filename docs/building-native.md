# Build Orca Kinship on Windows

Kinship distributes its native changes as a patch against OrcaSlicer 2.5.4.
The [source record](../native/source.json) pins the upstream commit and
identifies the patch. Use a short path for your checkout and run the commands
from the repository root in PowerShell 7.

## Prerequisites

- Windows x64, Visual Studio 2022 or Build Tools with Desktop development
  with C++, Windows SDK and the Visual Studio CMake tools
- Git, PowerShell 7, Python 3.12 or later and internet access for dependencies
- Portable Strawberry Perl from [the pinned download record](../native/perl-provenance.json)

## Windows build directory

Keep local builds, downloads and installer staging in Documents. These changes
apply to the current shell and child processes.

```powershell
$root = Join-Path $env:USERPROFILE 'Documents\OrcaBuilds'
$build = Join-Path $root 'opbuild'
$downloads = Join-Path $build 'downloads'
New-Item -ItemType Directory -Path $downloads -Force | Out-Null
$env:TEMP = $root
$env:TMP = $root
$env:UV_CACHE_DIR = Join-Path $build 'uv-cache'
```

For a fresh setup, download and verify Perl before extracting it. If you
already have the matching version at the path below, skip this step.

```powershell
$perl = Get-Content native/perl-provenance.json -Raw | ConvertFrom-Json
$archive = Join-Path $downloads $perl.name
Invoke-WebRequest -Uri $perl.browser_download_url -OutFile $archive
if ('sha256:' + (Get-FileHash $archive).Hash -ne $perl.digest) { throw 'Perl checksum mismatch' }
Expand-Archive -LiteralPath $archive -DestinationPath "$build/strawberry"
if (!(Test-Path "$build/strawberry/perl/bin/perl.exe")) { throw 'Check Perl layout' }
```

## Reconstruct the source from a public snapshot

Start with an empty `native/orca` destination. Stop if any Git command fails.

```powershell
$pin = Get-Content native/source.json -Raw | ConvertFrom-Json
git clone --no-checkout $pin.repository native/orca
git -C native/orca checkout --detach $pin.upstream_revision
git -C native/orca apply --check "../$($pin.patch)"
if ($LASTEXITCODE) { throw 'Patch does not match upstream' }
git -C native/orca apply "../$($pin.patch)"
if ($LASTEXITCODE) { throw 'Could not apply the Kinship patch' }
```

## Build the application

```powershell
./tools/Build-OrcaKinship.ps1 -Phase Dependencies
./tools/Build-OrcaKinship.ps1 -Phase App
./tools/Build-OrcaKinship.ps1 -Phase Tests
```

Wait for Dependencies to succeed before starting App. The default is four
parallel jobs. Use `-Jobs 2` to reduce memory use. Logs are in `native/`.
The Windows Release executable is `$build/app/src/Release/orca-kinship.exe`.
The Tests phase runs focused plate-context checks.

The native feature flag remains `ORCA_POD_NATIVE_PLATES`. The patch also
retains the `orca_pod_printer_context` key for existing 3MF projects.
The build script enables Kinship and disables the optional CAD tab and Python
stub generation. It copies the settings catalog and release metadata into
the native resource tree. See [Windows packaging](windows-installer.md)
to build a distributable installer.

## Full Windows regression run

For manual commands, use a PowerShell session with the build environment below.
Run this after the Release application build. Point `$cmake` at the Visual Studio
CMake executable if it is not on PATH. The utility tests require NumPy in their
own embedded Python runtime. The version here follows the upstream 2.5.4
`scripts/run_unit_tests.sh` pin. Recheck it after rebuilding the test target.

```powershell
$env:TEMP = Join-Path $env:USERPROFILE 'Documents\OrcaBuilds'
$env:TMP = $env:TEMP
$build = Join-Path $env:TEMP 'opbuild'
$env:UV_CACHE_DIR = Join-Path $build 'uv-cache'
$cmake = (Get-Command cmake.exe).Source
$ctest = Join-Path (Split-Path $cmake) 'ctest.exe'
& $cmake --build "$build/app" --config Release --parallel 4 --target libslic3r_tests slic3rutils_tests fff_print_tests libnest2d_tests sla_print_tests filament_group_tests
if ($LASTEXITCODE) { throw 'Native test build failed' }
$utils = Join-Path $build 'app/tests/slic3rutils/Release'
& "$utils/tools/uv/uv.exe" pip install --python "$utils/python/python.exe" --only-binary :all: numpy==2.5.3
if ($LASTEXITCODE) { throw 'Test NumPy installation failed' }
& $ctest --test-dir "$build/app/tests" -C Release -LE 'NotWorking|RequiresApp' --no-tests=error --output-on-failure -j 3
if ($LASTEXITCODE) { throw 'Native test failures' }
python -B -m unittest discover -s tests
```

### Preset sync tests

After building `libslic3r_tests` above, run the focused checks from the same
PowerShell session. They use temporary preset files and require no sign-in.

```powershell
& "$build/app/tests/libslic3r/Release/libslic3r_tests.exe" "[LocalPresetSync]"
if ($LASTEXITCODE) { throw 'Preset sync tests failed' }
```

## Isolated application tests

Use a separate test executable with a suffix. These commands create
disposable settings, use simulated printers and save results under
`native/integration-runs/`. No real printer or saved connection is required.

```powershell
./tools/Build-OrcaKinship.ps1 -Phase App -IntegrationTests -IntegrationSuffix '-qa'
$exe = "$build/app/src/Release/orca-pod-integration-qa.exe"
python tools/test_native_plates.py --exe $exe --dispatch-test
python tools/test_native_fleet.py --exe $exe --connections examples/loopback-connections.json --skip-live-dashboards
python tools/test_native_family.py --exe $exe --queued-start
python tools/test_native_nozzle_switch.py --exe $exe --checks nozzles
python tools/test_native_mesh_optimization.py --exe $exe
python tools/test_native_cut.py --exe $exe --threads
```

The integration builds use the existing `ORCA_POD_INTEGRATION_TESTS` flag.
Rebuild with `./tools/Build-OrcaKinship.ps1 -Phase App` before packaging.
The installer rejects test builds. See [validation](validation.md) for
coverage and [test fixtures](../examples/README.md) for the sample projects.
