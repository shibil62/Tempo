from pathlib import Path
import shutil,subprocess,os,re
version=os.environ.get('TEMPO_VERSION','3.0.0').lstrip('v')
if not re.fullmatch(r'\d+\.\d+\.\d+',version): raise ValueError('TEMPO_VERSION must look like 3.0.1')
here=Path(__file__).resolve().parent
os.chdir(here)
build=here.parent/'build'
if any((build/n).exists() for n in ('ffmpeg.exe','ffprobe.exe')): raise RuntimeError('Use a clean staging directory without media tools')
for name in ('media_tools.py','LICENSE','PRIVACY.md','tempo.py','timeline.py','engine.py','start.py','Tempo.ico','README.md','NOTICE.txt'):
    shutil.copy2(name,build/name)
shutil.copytree('icons',build/'icons',dirs_exist_ok=True)
for name in ('pythonw.exe','python312.zip','python312._pth','_tkinter.pyd','tkinter/__init__.py','tcl/tcl8.6/init.tcl','tcl/tk8.6/tk.tcl'):
    assert (build/name).stat().st_size>0,name
def compile_nsis(script):
    subprocess.run(['makensis','-V2','-DVERSION='+version,script],check=True)
compile_nsis('launcher.nsi')
with open('remove.nsh','w') as out:
    for p in sorted(build.rglob('*'),reverse=True):
        op='Delete' if p.is_file() else 'RMDir'
        name=str(p.relative_to(build)).replace('/','\\')
        print(f'{op} "$INSTDIR\\{name}"',file=out)
compile_nsis('installer.nsi')
