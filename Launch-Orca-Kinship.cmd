@echo off
setlocal
set "KINSHIP_EXE=%LOCALAPPDATA%\Programs\Orca Kinship\orca-kinship.exe"
set "ORCA_POD_TEST_DIR="
set "ORCA_POD_TEST_MODE="
if not exist "%KINSHIP_EXE%" (
    echo Install the current Orca Kinship Release build first.
    exit /b 1
)
start "Orca Kinship" "%KINSHIP_EXE%" %*
