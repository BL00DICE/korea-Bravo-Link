"""Windows named mutex, scoped to the current interactive session."""
import ctypes
from ctypes import wintypes
import sys

def acquire():
    if sys.platform != 'win32':
        return True
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    create = k.CreateMutexW
    create.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)
    create.restype = wintypes.HANDLE
    ctypes.set_last_error(0)
    handle = create(None, False, r'Local\KoreaBravoLink.Community.SingleInstance')
    error = ctypes.get_last_error()
    if not handle:
        raise ctypes.WinError(error)
    if error == 183:
        release(handle)
        return None
    return handle

def release(handle):
    if sys.platform == 'win32' and handle:
        close = ctypes.WinDLL('kernel32', use_last_error=True).CloseHandle
        close.argtypes = (wintypes.HANDLE,)
        close.restype = wintypes.BOOL
        close(handle)
