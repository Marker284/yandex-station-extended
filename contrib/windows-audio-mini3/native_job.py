"""Terminate native audio children automatically if the Windows bridge exits."""
import ctypes as c
from ctypes import wintypes as w


class Basic(c.Structure):
    _fields_ = [('user', c.c_int64), ('job', c.c_int64), ('flags', w.DWORD),
                ('minimum', c.c_size_t), ('maximum', c.c_size_t), ('active', w.DWORD),
                ('affinity', c.c_size_t), ('priority', w.DWORD), ('scheduling', w.DWORD)]


class IO(c.Structure):
    _fields_ = [(name, c.c_uint64) for name in ('ro', 'wo', 'oo', 'rb', 'wb', 'ob')]


class Extended(c.Structure):
    _fields_ = [('basic', Basic), ('io', IO), ('process_memory', c.c_size_t),
                ('job_memory', c.c_size_t), ('peak_process', c.c_size_t), ('peak_job', c.c_size_t)]


class NativeJob:
    def __init__(self):
        self.api = c.WinDLL('kernel32', use_last_error=True)
        self.api.CreateJobObjectW.restype = w.HANDLE
        self.api.SetInformationJobObject.argtypes = [w.HANDLE, c.c_int, c.c_void_p, w.DWORD]
        self.api.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
        self.api.CloseHandle.argtypes = [w.HANDLE]
        self.handle = self.api.CreateJobObjectW(None, None)
        info = Extended()
        info.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not self.api.SetInformationJobObject(self.handle, 9, c.byref(info), c.sizeof(info)):
            raise c.WinError(c.get_last_error())

    def add(self, process):
        if not self.api.AssignProcessToJobObject(self.handle, w.HANDLE(int(process._handle))):
            process.terminate()
            raise c.WinError(c.get_last_error())

    def close(self):
        self.api.CloseHandle(self.handle)
