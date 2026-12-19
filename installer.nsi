Unicode true
Target amd64-unicode
!include "MUI2.nsh"
Name "Tempo"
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
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tempo" "DisplayVersion" "3.0.0"
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tempo" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
Delete "$SMPROGRAMS\Tempo.lnk"
Delete "$DESKTOP\Tempo.lnk"
DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tempo"
!include "remove.nsh"
Delete "$INSTDIR\Uninstall.exe"
RMDir "$INSTDIR"
SectionEnd
