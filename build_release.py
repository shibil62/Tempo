"""Build from a fresh staging directory on Debian 13 x64."""
import hashlib, os, shutil, subprocess, sys, tempfile, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = 'https://www.python.org/ftp/python/3.12.10/'
INPUTS = {
    'python-3.12.10-embed-amd64.zip': '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3',
    'amd64/tcltk.msi': '55c96ffad69b1c834aa52e11b9ce41637a178ba6ad6607e83956044834276e2a',
}

def main():
    with tempfile.TemporaryDirectory() as temp:
        job=Path(temp)
        stage=job/'build'
        stage.mkdir()
        for key,expected in INPUTS.items():
            file=job/Path(key).name
            with urllib.request.urlopen(URL+key,timeout=90) as src, file.open('wb') as dest:
                shutil.copyfileobj(src,dest)
            with file.open('rb') as src:
                if hashlib.file_digest(src,'sha256').hexdigest()!=expected:
                    raise ValueError('Checksum mismatch for '+key)
            if file.suffix=='.zip':
                with zipfile.ZipFile(file) as z:
                    z.extractall(stage)
            else:
                subprocess.run(['msiextract','-C',str(job/'tk'),str(file)],check=True,stdout=subprocess.DEVNULL)
        tk=job/'tk'
        for source in (tk/'DLLs').iterdir():
            shutil.copy2(source,stage)
        shutil.copytree(tk/'Lib'/'tkinter',stage/'tkinter')
        shutil.copytree(tk/'tcl',stage/'tcl')
        source=job/'Tempo'
        shutil.copytree(ROOT,source,ignore=shutil.ignore_patterns('.git','__pycache__','dist','*.exe','remove.nsh'))
        subprocess.run([sys.executable,str(source/'package.py')],check=True)
        dest=ROOT/'dist'
        dest.mkdir(exist_ok=True)
        setup=dest/'Tempo-3-Setup.exe'
        shutil.copyfile(job/setup.name,setup)
        shutil.make_archive(str(dest/'Tempo-stage'),'zip',stage)
        sha=hashlib.sha256(setup.read_bytes()).hexdigest()
        (dest/'SHA256SUMS.txt').write_text(f'{sha}  {setup.name}\n')
        print(sha)

if __name__=='__main__':
    main()
