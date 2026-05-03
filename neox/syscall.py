"""
neox.syscall
────────────
Layer 1 — eng past daraja.
To'g'ridan-to'g'ri OS syscall'larini chaqiradi.

Linux: ctypes + syscall()
macOS: ctypes + syscall()
Windows: qo'llab-quvvatlanmaydi (stub bor)
"""

import sys
import ctypes
import ctypes.util
import platform

from .const import IS_LINUX, IS_MACOS
from .errors import SyscallError


# ─── Platform setup ──────────────────────────────────────────
_libc = None

def _get_libc() -> ctypes.CDLL:
    global _libc
    if _libc is None:
        if IS_LINUX:
            _libc = ctypes.CDLL("libc.so.6", use_errno=True)
        elif IS_MACOS:
            _libc = ctypes.CDLL("libc.dylib", use_errno=True)
        else:
            raise OSError("neox: bu platform qo'llab-quvvatlanmaydi (faqat Linux/macOS)")
    return _libc


# ─── Core syscall funksiyasi ─────────────────────────────────
def syscall(num: int, *args) -> int:
    """
    Layer 1: To'g'ridan-to'g'ri syscall.
    
    Parametrlar:
        num  : syscall raqami (const.SYS.* dan)
        args : syscall argumentlari (max 6 ta)
    
    Qaytaradi:
        int — syscall return value
        manfiy → xato (errno)
    
    Misol:
        # write(1, b"hi", 2)
        syscall(1, 1, ctypes.c_char_p(b"hi"), 2)
    """
    if not isinstance(num, int):
        raise TypeError(f"syscall num int bo'lishi kerak, {type(num).__name__} emas")
    if len(args) > 6:
        raise ValueError("syscall maksimum 6 ta argument oladi")

    libc = _get_libc()
    libc.syscall.restype = ctypes.c_long
    libc.syscall.argtypes = None  # variadic

    # Argumentlarni c_long ga o'tkazish
    c_args = []
    for a in args:
        if isinstance(a, int):
            c_args.append(ctypes.c_long(a))
        elif isinstance(a, (bytes, bytearray)):
            c_args.append(ctypes.c_char_p(bytes(a)))
        elif isinstance(a, ctypes.Array):
            c_args.append(a)
        elif a is None:
            c_args.append(ctypes.c_long(0))
        else:
            c_args.append(a)

    ret = libc.syscall(ctypes.c_long(num), *c_args)
    return int(ret)


def syscall_check(num: int, *args) -> int:
    """
    syscall() + avtomatik xato tekshiruv.
    Muvaffaqiyatsiz bo'lsa SyscallError raise qiladi.
    """
    ret = syscall(num, *args)
    if ret < 0:
        raise SyscallError(num, ret)
    return ret


# ─── Buffer yordamchilari ────────────────────────────────────
def make_buffer(size: int) -> ctypes.Array:
    """Syscall uchun raw C buffer yaratadi."""
    return (ctypes.c_char * size)()


def buffer_to_bytes(buf: ctypes.Array, n: int) -> bytes:
    """C bufferdan bytes olish."""
    return bytes(buf[:n])


def ptr(buf) -> int:
    """Buffer yoki bytes ob'ektining xotira manzili."""
    if isinstance(buf, ctypes.Array):
        return ctypes.addressof(buf)
    elif isinstance(buf, (bytes, bytearray)):
        return id(buf)  # CPython implementation detail
    return ctypes.addressof(buf)


# ─── Platform info ────────────────────────────────────────────
def platform_info() -> dict:
    """Joriy platform haqida ma'lumot."""
    return {
        "os": sys.platform,
        "arch": platform.machine(),
        "bits": 64 if sys.maxsize > 2**32 else 32,
        "python": sys.version,
        "libc": "libc.so.6" if IS_LINUX else "libc.dylib",
    }


def supported() -> bool:
    """Bu platform neox tomonidan qo'llab-quvvatlanadimi?"""
    return IS_LINUX or IS_MACOS
