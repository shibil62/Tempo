Unicode true
!ifndef VERSION
!define VERSION "3.0.0"
!endif
Target amd64-unicode
!include "MUI2.nsh"
Name "Tempo"
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=1033 "ProductName" "Tempo"
VIAddVersionKey /LANG=1033 "ProductVersion" "${VERSION}"
VIAddVersionKey /LANG=1033 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=1033 "FileDescription" "Tempo Windows installer"
VIAddVersionKey /LANG=1033 "LegalCopyright" "Copyright 2026 Shibil"
OutFile "../Tempo-3-Setup.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Tempo"
SetCompressor zlib
!define MUI_ICON "Tempo.ico"
!define MUI_UNICON "Tempo.ico"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\Tempo.exe"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Section
SetOutPath "$INSTDIR"
File /r "../build/*"
WriteUninstaller "$INSTDIR\Uninstall.exe"
CreateShortCut "$SMPROGRAMS\Tempo.lnk" "$INSTDIR\Tempo.exe"
CreateShortCut "$DESKTOP\Tempo.lnk" "$INSTDIR\Tempo.exe"
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tempo" "DisplayName" "Tempo"
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tempo" "DisplayVersion" "${VERSION}"
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tempo" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
Delete "$SMPROGRAMS\Tempo.lnk"
Delete "$DESKTOP\Tempo.lnk"
DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tempo"
IfFileExists "$INSTDIR\.tempo-ffmpeg" 0 +2
Delete "$INSTDIR\ffmpeg.exe"
IfFileExists "$INSTDIR\.tempo-ffprobe" 0 +2
Delete "$INSTDIR\ffprobe.exe"
Delete "$INSTDIR\.tempo-ffmpeg"
Delete "$INSTDIR\.tempo-ffprobe"
!include "remove.nsh"
Delete "$INSTDIR\Uninstall.exe"
RMDir "$INSTDIR"
SectionEnd
