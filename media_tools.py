"""Fetch pinned standalone media tools only after the user opts in."""
from pathlib import Path
import hashlib, os, shutil, tarfile, tempfile, threading, urllib.request, zipfile

MEDIA = (
    ('ffmpeg', 'https://files.pythonhosted.org/packages/2c/c6/fa760e12a2483469e2bf5058c5faff664acf66cadb4df2ad6205b016a73d/imageio_ffmpeg-0.6.0-py3-none-win_amd64.whl',
     '02fa47c83703c37df6bfe4896aab339013f62bf02c5ebf2dce6da56af04ffc0a',
     'imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe',
     '2ce797a0f88d7f067180338fb227f7b1928ea727bd9a4d7a1d022f7c52af71a3'),
    ('ffprobe', 'https://registry.npmjs.org/@ffprobe-installer/win32-x64/-/win32-x64-5.1.0.tgz',
     '97992b5e3b651c7df625831fd369eecc5ec0e9532ac98921138b1c4fbc8de96e',
     'package/ffprobe.exe',
     'f28c4751e7367205267025aaf0fcfc921e34d9b7edaa46bd9c8abaf367fc9051')
)

def verify(path, expected):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError('File integrity check failed for '+path.name)

def prepare(folder, missing):
    with tempfile.TemporaryDirectory(dir=folder) as work:
        for name,url,digest,member,exe_digest in MEDIA:
            if name not in missing:
                continue
            file=Path(work)/name
            exe=file.with_suffix('.exe')
            with urllib.request.urlopen(url,timeout=45) as src, file.open('wb') as dst:
                shutil.copyfileobj(src,dst)
            verify(file,digest)
            if name=='ffmpeg':
                with zipfile.ZipFile(file) as z, z.open(member) as src, exe.open('wb') as dst:
                    shutil.copyfileobj(src,dst)
            else:
                with tarfile.open(file,'r:gz') as z, z.extractfile(member) as src, exe.open('wb') as dst:
                    shutil.copyfileobj(src,dst)
            verify(exe,exe_digest)
            os.replace(exe,folder/exe.name)
            (folder/(".tempo-"+name)).touch()

def setup(root, folder, missing):
    from tkinter import messagebox, Label, StringVar
    root.withdraw()
    if os.name!='nt' or not messagebox.askyesno('Tempo • Media tools',
        'Missing tools: '+', '.join(missing)+'.\n\nDownload the missing Windows x64 tools from PyPI and npm (up to 60 MB)? Tempo will verify the files and store them beside the app. No videos are sent.\n\nChoose No to exit and install FFmpeg with FFprobe yourself.'):
        return False
    text=StringVar(root,value='Downloading and checking media tools…')
    label=Label(root,textvariable=text,padx=28,pady=26)
    label.pack()
    root.title('Tempo')
    root.deiconify()
    error=[]
    def worker():
        try:
            prepare(folder,missing)
        except Exception as exc:
            error.append(str(exc))
    thread=threading.Thread(target=worker)
    thread.start()
    root.protocol('WM_DELETE_WINDOW',lambda:None)
    def poll():
        if thread.is_alive():
            root.after(150,poll)
        else:
            root.quit()
    root.after(150,poll)
    root.mainloop()
    label.destroy()
    if error:
        messagebox.showerror('Tempo',error[0]+'\nInstall FFmpeg and FFprobe manually, then reopen Tempo.')
    return not error
