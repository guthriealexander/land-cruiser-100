"""Optional per-worker commit limit for Windows batch geometry fitting.

Only the current fit worker is assigned. Neither the parent shell nor
other Blender sessions are touched. Hold the handle until process exit.
"""
import os
import sys


def guard():
    mib=int(os.environ.get('LC_FIT_LIMIT_MB','0'))
    if not mib or sys.platform!='win32':
        return None
    from ctypes import (WinDLL, Structure, POINTER, c_longlong, c_size_t, c_ulonglong,
                        c_void_p, sizeof, byref, WinError, get_last_error)
    from ctypes.wintypes import BOOL, DWORD, HANDLE

    class Basic(Structure):
        _fields_=[('process_time',c_longlong),('job_time',c_longlong),
                  ('flags',DWORD),('min_ws',c_size_t),('max_ws',c_size_t),
                  ('active',DWORD),('affinity',c_size_t),('priority',DWORD),
                  ('schedule',DWORD)]

    class Limits(Structure):
        _fields_=[('basic',Basic),('io',c_ulonglong*6),
                  ('process_limit',c_size_t),('job_limit',c_size_t),
                  ('process_peak',c_size_t),('job_peak',c_size_t)]

    api=WinDLL('kernel32',use_last_error=True)
    create=api.CreateJobObjectW
    create.argtypes=[c_void_p,c_void_p]
    create.restype=HANDLE
    setinfo=api.SetInformationJobObject
    setinfo.argtypes=[HANDLE,DWORD,POINTER(Limits),DWORD]
    setinfo.restype=BOOL
    assign=api.AssignProcessToJobObject
    assign.argtypes=[HANDLE,HANDLE]
    assign.restype=BOOL
    api.GetCurrentProcess.restype=HANDLE
    h=create(None,None)
    if not h:raise WinError(get_last_error())
    caps=Limits()
    caps.basic.flags=0x100  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
    caps.process_limit=mib*1024*1024
    if not setinfo(h,9,byref(caps),sizeof(caps)):raise WinError(get_last_error())
    if not assign(h,api.GetCurrentProcess()):raise WinError(get_last_error())
    print('Fit worker limit',mib,'MiB',flush=True)
    return h
