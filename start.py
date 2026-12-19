import sys,runpy,traceback,ctypes
sys.dont_write_bytecode=True
try:
    runpy.run_module('tempo',run_name='__main__')
except Exception:
    ctypes.windll.user32.MessageBoxW(None,traceback.format_exc(),'Tempo startup error',16)
