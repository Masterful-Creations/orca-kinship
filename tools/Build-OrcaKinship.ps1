param(
    [ValidateSet('Dependencies', 'App', 'Tests', 'All')]
    [string]$Phase = 'All',
    [string]$BuildRoot,
    [ValidateRange(1, 12)]
    [int]$Jobs = 4,
    [switch]$IntegrationTests,
    [ValidatePattern('^[A-Za-z0-9_-]*$')]
    [string]$IntegrationSuffix = ''
)

$ErrorActionPreference = 'Stop'
& "$PSScriptRoot/Invoke-OrcaBuildEnvironment.ps1" -BuildRoot $BuildRoot -Action {
    param($BuildRoot)

    $podWorkspace = Split-Path $PSScriptRoot -Parent
    $podSource = Join-Path $podWorkspace 'native/orca'
    $podCatalogDir = Join-Path $podSource 'resources/kinship'
    New-Item -ItemType Directory -Force -Path $podCatalogDir | Out-Null
    Copy-Item -LiteralPath (Join-Path $podWorkspace 'orca_kinship/data/community_recommendations.json') -Destination (Join-Path $podCatalogDir 'community-recommendations.json')
    Copy-Item -LiteralPath (Join-Path $podWorkspace 'packaging/windows/release.json') -Destination (Join-Path $podCatalogDir 'build-info.json')
    $podVswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
    $podCmake = & $podVswhere -latest -products '*' -find 'Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe' | Select-Object -First 1
    if (!$podCmake) { throw 'Visual Studio C++ tools and bundled CMake are required.' }
    $podPerl = Join-Path $BuildRoot 'strawberry/perl/bin/perl.exe'
    if (!(Test-Path -LiteralPath $podPerl)) { throw "Native Strawberry Perl is required at $podPerl. See native/perl-provenance.json." }
    $env:PATH = "$(Split-Path $podCmake);$(Split-Path $podPerl);$env:PATH"
    $env:PERL_BADLANG = '0'
    $env:CMAKE_BUILD_PARALLEL_LEVEL = "$Jobs"
    $podDeps = Join-Path $BuildRoot 'deps'
    $podApp = Join-Path $BuildRoot 'app'
    $podLogs = Join-Path $podWorkspace 'native'

    # MSBuild/cmd forwarding drops empty injected Git config values, leaving an
    # invalid GIT_CONFIG_COUNT. Dependency patches only use local git init/apply.
    $podPreviousGitConfigCount = [Environment]::GetEnvironmentVariable('GIT_CONFIG_COUNT')
    $env:GIT_CONFIG_COUNT = '0'
    Push-Location $podSource
    try {
        if ($Phase -in @('Dependencies', 'All')) {
            $podDownload = (Join-Path $BuildRoot 'downloads').Replace('\', '/')
            & .\build_win.bat -d --vs 2022 --deps-dir $podDeps -j $Jobs --deps-args "-DSLIC3R_CAD=OFF -DDEP_DOWNLOAD_DIR=$podDownload" *> (Join-Path $podLogs 'deps-build.log')
            if ($LASTEXITCODE) { throw "Dependency build failed: native/deps-build.log (exit $LASTEXITCODE)." }
        }
        if ($Phase -in @('App', 'Tests', 'All')) {
            $podTarget = if ($Phase -eq 'Tests') { 'libslic3r_tests' } else { 'OrcaSlicer_app_gui' }
            $podIntegration = if ($IntegrationTests) { 'ON' } else { 'OFF' }
            & .\build_win.bat -s --tests --no-gettext --vs 2022 --deps-dir $podDeps --build-dir $podApp -j $Jobs --slicer-target $podTarget --slicer-args "-DORCA_POD_NATIVE_PLATES=ON -DSLIC3R_CAD=OFF -DORCA_BUILD_PYTHON_STUBGEN_MODULE=OFF -DORCA_POD_INTEGRATION_TESTS=$podIntegration -DORCA_POD_INTEGRATION_SUFFIX=$IntegrationSuffix" *> (Join-Path $podLogs 'app-build.log')
            if ($LASTEXITCODE) { throw "Application build failed: native/app-build.log (exit $LASTEXITCODE)." }
        }
        if ($Phase -in @('Tests', 'All')) {
            & $podCmake --build $podApp --config Release --target libslic3r_tests --parallel $Jobs
            if ($LASTEXITCODE) { throw 'Building libslic3r_tests failed.' }
            & (Join-Path $podApp 'tests/libslic3r/Release/libslic3r_tests.exe') '[PlatePrinterContext]' --order rand
            if ($LASTEXITCODE) { throw 'Plate printer context tests failed.' }
        }
        Write-Output "Build root: $BuildRoot"
        $podExe = if ($IntegrationTests) { "orca-pod-integration$IntegrationSuffix.exe" } else { 'orca-kinship.exe' }
        Write-Output "GUI executable: $podApp/src/Release/$podExe"
    } finally {
        Pop-Location
        if ($null -eq $podPreviousGitConfigCount) {
            Remove-Item Env:GIT_CONFIG_COUNT -ErrorAction SilentlyContinue
        } else {
            $env:GIT_CONFIG_COUNT = $podPreviousGitConfigCount
        }
    }
}
