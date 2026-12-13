"""Per-user background supervisor; no administrator rights required."""
import ctypes
from ctypes import wintypes
import pathlib
import subprocess
import sys
import time

root = pathlib.Path(__file__).resolve().parent
ctypes.windll.kernel32.CreateMutexW.restype = wintypes.HANDLE
mutex = ctypes.windll.kernel32.CreateMutexW(None, False, 'Local\\StationMini3AudioSupervisor')
if ctypes.windll.kernel32.GetLastError() == 183:
    raise SystemExit(0)
stop = root / 'bridge.stop'
child = None
try:
    while not stop.exists():
        child = subprocess.Popen([sys.executable, str(root / 'station_bridge_native.py')],
                                 cwd=root, creationflags=subprocess.CREATE_NO_WINDOW)
        while child.poll() is None and not stop.exists():
            time.sleep(1)
        if stop.exists():
            break
        time.sleep(3)
finally:
    if child is not None and child.poll() is None:
        child.terminate()
        child.wait(timeout=5)
    ctypes.windll.kernel32.CloseHandle(mutex)
