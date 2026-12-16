# Scope temporary files to this build, including nested installer builds.
param(
    [string]$BuildRoot,
    [Parameter(Mandatory)]
    [scriptblock]$Action
)

$ErrorActionPreference = 'Stop'
$orcaBuilds = Join-Path $env:USERPROFILE 'Documents\OrcaBuilds'
[System.IO.Directory]::CreateDirectory($orcaBuilds) | Out-Null
if (!$BuildRoot) {
    $BuildRoot = Join-Path $orcaBuilds 'opbuild'
}

$previousTemp = $env:TEMP
$previousTmp = $env:TMP
try {
    $env:TEMP = $orcaBuilds
    $env:TMP = $orcaBuilds
    & $Action $BuildRoot
} finally {
    $env:TEMP = $previousTemp
    $env:TMP = $previousTmp
}
