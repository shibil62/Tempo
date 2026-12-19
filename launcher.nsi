Unicode true
Target amd64-unicode
Name "Tempo"
VIProductVersion "3.0.0.0"
VIAddVersionKey /LANG=1033 "ProductName" "Tempo"
VIAddVersionKey /LANG=1033 "ProductVersion" "3.0.0"
VIAddVersionKey /LANG=1033 "FileVersion" "3.0.0"
VIAddVersionKey /LANG=1033 "FileDescription" "Tempo video editor"
VIAddVersionKey /LANG=1033 "LegalCopyright" "Copyright 2026 Shibil"
OutFile "../build/Tempo.exe"
Icon "Tempo.ico"
RequestExecutionLevel user
SilentInstall silent
AutoCloseWindow true
Section
SetOutPath "$EXEDIR"
ClearErrors
Exec '"$EXEDIR\pythonw.exe" "$EXEDIR\start.py"'
IfErrors 0 +2
MessageBox MB_OK|MB_ICONSTOP "Tempo could not launch. Please reinstall the application."
SectionEnd
