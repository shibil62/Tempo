Unicode true
Target amd64-unicode
Name "Tempo"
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
