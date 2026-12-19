Unicode true
ManifestDPIAware true
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 32
Name "Orca Kinship"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\Orca Kinship"
InstallDirRegKey HKCU "Software\Masterful Creations\Orca Kinship" "InstallDir"
Icon "${PAYLOAD}\OrcaKinship.ico"
UninstallIcon "${PAYLOAD}\OrcaKinship.ico"
VIProductVersion "${APP_FILE_VERSION}"
VIAddVersionKey "ProductName" "Orca Kinship"
VIAddVersionKey "CompanyName" "Masterful Creations STEAM Academy"
VIAddVersionKey "FileDescription" "Orca Kinship Setup"
VIAddVersionKey "FileVersion" "${APP_VERSION}"
VIAddVersionKey "LegalCopyright" "OrcaSlicer contributors and Masterful Creations STEAM Academy"

!include MUI2.nsh
!include LogicLib.nsh
!include x64.nsh
!include WinVer.nsh
!include WordFunc.nsh
!include StrFunc.nsh
${StrRep}

!define MUI_ABORTWARNING
!define MUI_ICON "${PAYLOAD}\OrcaKinship.ico"
!define MUI_UNICON "${PAYLOAD}\OrcaKinship.ico"
!define MUI_WELCOMEPAGE_TITLE "Welcome to Orca Kinship"
!define MUI_WELCOMEPAGE_TEXT "Orca Kinship is an independent, experimental fork of OrcaSlicer. It lets you use different printers in one project.$\r$\n$\r$\nSetup installs Kinship for your Windows account, alongside OrcaSlicer.$\r$\n$\r$\nMaintained by @mmalpartida at Masterful Creations STEAM Academy."
!define MUI_FINISHPAGE_RUN "$INSTDIR\orca-kinship.exe"
!define MUI_FINISHPAGE_RUN_NOTCHECKED
!define MUI_FINISHPAGE_RUN_TEXT "Open Orca Kinship"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${PAYLOAD}\LICENSE.txt"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH
!insertmacro MUI_LANGUAGE "English"

Function .onInit
  SetShellVarContext current
  SetRegView 64
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "This installer requires 64-bit Windows." /SD IDOK
    Abort
  ${EndIf}
  ${IfNot} ${AtLeastWin10}
    MessageBox MB_ICONSTOP "Orca Kinship requires Windows 10 or later." /SD IDOK
    Abort
  ${EndIf}
FunctionEnd

Function CheckWebView2
  SetRegView 32
  ReadRegStr $0 HKLM "Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}" "pv"
  ${If} $0 == ""
    ReadRegStr $0 HKCU "Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}" "pv"
  ${EndIf}
  SetRegView 64
  ${If} $0 == ""
    ReadRegStr $0 HKCU "Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}" "pv"
  ${EndIf}
  ${If} $0 == ""
  ${OrIf} $0 == "0.0.0.0"
    DetailPrint "Installing Microsoft WebView2 Runtime (internet connection required)..."
    ExecWait '"$INSTDIR\redist\MicrosoftEdgeWebview2Setup.exe" /silent /install' $1
    ${If} $1 != 0
    ${AndIf} $1 != 3010
      MessageBox MB_ICONSTOP "Microsoft WebView2 could not be installed. Check your internet connection and run Setup again." /SD IDOK
      SetErrorLevel 2
      Abort
    ${EndIf}
  ${EndIf}
FunctionEnd

Function SnapshotKinship
  ; A previous release's data may include newer formats. Never silently downgrade.
  ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "DisplayVersion"
  StrCmp $0 "" backup_data
  ${StrRep} $1 "$0" "-preview." "."
  ${VersionCompare} "$1" "${APP_FILE_VERSION}" $2
  StrCmp $2 1 0 backup_data
  MessageBox MB_YESNO|MB_DEFBUTTON2|MB_ICONEXCLAMATION "A newer Kinship ($0) is installed. Older versions may be unable to read your queue and history. Install ${APP_VERSION} anyway?" /SD IDNO IDYES backup_data
  Abort

  backup_data:
  IfFileExists "$APPDATA\OrcaKinship\*.*" 0 snapshot_done
  System::Call 'kernel32::GetTickCount64() l .r0'
  StrCpy $1 "$LOCALAPPDATA\OrcaKinship\Backups\setup-${APP_VERSION}-$0"
  IfFileExists "$1\*.*" snapshot_failed
  ClearErrors
  CreateDirectory "$1"
  IfErrors snapshot_failed
  DetailPrint "Backing up settings, profiles and farm data to $1\data"
  nsExec::ExecToStack '"$SYSDIR\robocopy.exe" "$APPDATA\OrcaKinship" "$1\data" /E /XJ /R:1 /W:1 /NFL /NDL /NP /XD cache log python /XF *.lock'
  Pop $2
  Pop $3
  StrCmp $2 "error" snapshot_failed
  StrCmp $2 "timeout" snapshot_failed
  IntCmp $2 8 snapshot_failed snapshot_done snapshot_failed
  snapshot_failed:
  MessageBox MB_ICONSTOP "Could not back up Kinship data. Check free space and access to $LOCALAPPDATA\OrcaKinship\Backups. Nothing was installed." /SD IDOK
  Abort
  snapshot_done:
FunctionEnd

Section "Orca Kinship" ApplicationSection
  SectionIn RO
  SetShellVarContext current
  SetRegView 64
  ; Only an existing Kinship installation may be updated in place.
  IfFileExists "$INSTDIR\Kinship.install" owned_directory
  FindFirst $0 $1 "$INSTDIR\*"
  directory_check:
    StrCmp $1 "" directory_clear
    StrCmp $1 "." directory_next
    StrCmp $1 ".." directory_next
    FindClose $0
    MessageBox MB_ICONSTOP "Please choose a new empty folder for Orca Kinship." /SD IDOK
    Abort
  directory_next:
    FindNext $0 $1
    Goto directory_check
  directory_clear:
    FindClose $0
  owned_directory:
  IfFileExists "$INSTDIR\OrcaKinship.dll" 0 install_files
  ClearErrors
  FileOpen $0 "$INSTDIR\OrcaKinship.dll" a
  ${If} ${Errors}
    MessageBox MB_ICONSTOP "Close Orca Kinship before updating it." /SD IDOK
    Abort
  ${EndIf}
  FileClose $0
  install_files:
  Call SnapshotKinship
  SetOutPath "$INSTDIR"
  File /r "${PAYLOAD}\*"
  Call CheckWebView2
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Orca Kinship"
  CreateShortcut "$SMPROGRAMS\Orca Kinship\Orca Kinship.lnk" "$INSTDIR\orca-kinship.exe" "" "$INSTDIR\OrcaKinship.ico"
  CreateShortcut "$SMPROGRAMS\Orca Kinship\Uninstall Orca Kinship.lnk" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Masterful Creations\Orca Kinship" "InstallDir" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "DisplayName" "Orca Kinship"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "DisplayVersion" "${APP_VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "Publisher" "Masterful Creations STEAM Academy"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "QuietUninstallString" '$\"$INSTDIR\Uninstall.exe$\" /S'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "DisplayIcon" "$INSTDIR\OrcaKinship.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "URLInfoAbout" "https://masterfulcreations.com/"
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "NoModify" 1
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship" "NoRepair" 1
SectionEnd

Section "Desktop shortcut" DesktopSection
  CreateShortcut "$DESKTOP\Orca Kinship.lnk" "$INSTDIR\orca-kinship.exe" "" "$INSTDIR\OrcaKinship.ico"
SectionEnd

Function un.onInit
  SetShellVarContext current
  SetRegView 64
  ReadRegStr $0 HKCU "Software\Masterful Creations\Orca Kinship" "InstallDir"
  StrCmp $0 $INSTDIR 0 invalid_uninstall
  IfFileExists "$INSTDIR\Kinship.install" 0 invalid_uninstall
  ClearErrors
  FileOpen $0 "$INSTDIR\OrcaKinship.dll" a
  ${If} ${Errors}
    MessageBox MB_ICONSTOP "Close Orca Kinship before uninstalling it." /SD IDOK
    Abort
  ${EndIf}
  FileClose $0
  Return
  invalid_uninstall:
    MessageBox MB_ICONSTOP "The Orca Kinship installation could not be verified. Run Setup to repair it." /SD IDOK
    Abort
FunctionEnd

Section "Uninstall"
  ; Generated from the payload: delete only installed files, never user data.
  !include "${REMOVE_MANIFEST}"
  Delete "$DESKTOP\Orca Kinship.lnk"
  Delete "$SMPROGRAMS\Orca Kinship\Orca Kinship.lnk"
  Delete "$SMPROGRAMS\Orca Kinship\Uninstall Orca Kinship.lnk"
  RMDir "$SMPROGRAMS\Orca Kinship"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\OrcaKinship"
  DeleteRegKey HKCU "Software\Masterful Creations\Orca Kinship"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd

Function .onInstFailed
  SetErrorLevel 1
FunctionEnd

Function un.onUninstFailed
  SetErrorLevel 1
FunctionEnd
