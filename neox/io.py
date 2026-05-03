"""
neox.io
───────
Layer 2 — File descriptor bilan ishlash.
os moduli ustidagi minimal wrapper, syscall'larga yaqin.

Barcha operatsiyalar bytes bilan ishlaydi (string emas).
"""

import os
import ctypes

from .const import O, FD, SEEK, SYS, IS_LINUX
from .errors import IOError, InvalidArgError, check, ok
from .syscall import syscall, syscall_check, make_buffer, buffer_to_bytes


# ─── Open / Close ─────────────────────────────────────────────
def open(path: str | bytes, flags: int = O.RDONLY, mode: int = 0o644) -> int:
    """
    Faylni ochadi, file descriptor qaytaradi.
    
    Parametrlar:
        path  : fayl yo'li (str yoki bytes)
        flags : O.RDONLY | O.WRONLY | O.RDWR | O.CREAT | ...
        mode  : fayl yaratilganda ruxsatlar (default: 0o644)
    
    Qaytaradi:
        int — file descriptor (>= 0)
    
    Xato:
        IOError — fayl topilmasa yoki ruxsat yo'q bo'lsa
    
    Misol:
        fd = neox.open("/etc/hostname", O.RDONLY)
        fd = neox.open("out.txt", O.WRONLY | O.CREAT | O.TRUNC)
    """
    if isinstance(path, str):
        path = path.encode()
    if not isinstance(path, (bytes, bytearray)):
        raise InvalidArgError("path", path, "str yoki bytes")

    try:
        fd = os.open(path, flags, mode)
        return fd
    except OSError as e:
        raise IOError(f"open({path!r}) failed: {e.strerror}", e.errno) from e


def close(fd: int) -> int:
    """
    File descriptor'ni yopadi.
    
    Qaytaradi:
        0  — muvaffaqiyatli
        -1 — xato (exception yo'q, faqat kod)
    """
    if not isinstance(fd, int) or fd < 0:
        raise InvalidArgError("fd", fd, ">= 0 int")
    try:
        os.close(fd)
        return 0
    except OSError as e:
        return -e.errno


# ─── Read / Write ─────────────────────────────────────────────
def read(fd: int, size: int) -> bytes:
    """
    File descriptor'dan bytes o'qiydi.
    
    Parametrlar:
        fd   : file descriptor
        size : o'qiladigan max bayt soni
    
    Qaytaradi:
        bytes — o'qilgan ma'lumot (bo'sh = EOF)
    
    Misol:
        data = neox.read(fd, 1024)
    """
    if not isinstance(fd, int) or fd < 0:
        raise InvalidArgError("fd", fd, ">= 0 int")
    if not isinstance(size, int) or size <= 0:
        raise InvalidArgError("size", size, "> 0 int")

    try:
        return os.read(fd, size)
    except OSError as e:
        raise IOError(f"read(fd={fd}) failed: {e.strerror}", e.errno) from e


def write(fd: int, data: bytes | bytearray | str) -> int:
    """
    File descriptor'ga yozadi.
    
    Parametrlar:
        fd   : file descriptor
        data : yoziladigan ma'lumot (bytes, bytearray, yoki str)
    
    Qaytaradi:
        int — yozilgan bayt soni
    
    Misol:
        n = neox.write(FD.STDOUT, b"Hello, World!\\n")
    """
    if not isinstance(fd, int) or fd < 0:
        raise InvalidArgError("fd", fd, ">= 0 int")

    if isinstance(data, str):
        data = data.encode()
    elif isinstance(data, bytearray):
        data = bytes(data)

    if not isinstance(data, bytes):
        raise InvalidArgError("data", type(data).__name__, "bytes, bytearray yoki str")

    try:
        return os.write(fd, data)
    except OSError as e:
        raise IOError(f"write(fd={fd}) failed: {e.strerror}", e.errno) from e


# ─── Seek ────────────────────────────────────────────────────
def lseek(fd: int, offset: int, whence: int = SEEK.SET) -> int:
    """
    File descriptor'da joylashuvni o'zgartiradi.
    
    Parametrlar:
        fd     : file descriptor
        offset : siljish miqdori
        whence : SEEK.SET | SEEK.CUR | SEEK.END
    
    Qaytaradi:
        int — yangi joylashuv (boshidan)
    """
    if whence not in (SEEK.SET, SEEK.CUR, SEEK.END):
        raise InvalidArgError("whence", whence, "SEEK.SET | SEEK.CUR | SEEK.END")
    try:
        return os.lseek(fd, offset, whence)
    except OSError as e:
        raise IOError(f"lseek(fd={fd}) failed: {e.strerror}", e.errno) from e


# ─── Pipe ────────────────────────────────────────────────────
def pipe() -> tuple[int, int]:
    """
    Pipe yaratadi.
    
    Qaytaradi:
        (read_fd, write_fd) — tuple
    
    Misol:
        r, w = neox.pipe()
        neox.write(w, b"data")
        data = neox.read(r, 100)
    """
    try:
        r, w = os.pipe()
        return r, w
    except OSError as e:
        raise IOError(f"pipe() failed: {e.strerror}", e.errno) from e


# ─── Dup ─────────────────────────────────────────────────────
def dup(fd: int) -> int:
    """File descriptor nusxasini yaratadi."""
    try:
        return os.dup(fd)
    except OSError as e:
        raise IOError(f"dup(fd={fd}) failed: {e.strerror}", e.errno) from e


def dup2(fd: int, fd2: int) -> int:
    """fd ni fd2 ga nusxalaydi (eski fd2 yopiladi)."""
    try:
        return os.dup2(fd, fd2)
    except OSError as e:
        raise IOError(f"dup2(fd={fd}, fd2={fd2}) failed: {e.strerror}", e.errno) from e


# ─── Stat ────────────────────────────────────────────────────
def fstat(fd: int) -> os.stat_result:
    """File descriptor bo'yicha fayl ma'lumotlarini oladi."""
    try:
        return os.fstat(fd)
    except OSError as e:
        raise IOError(f"fstat(fd={fd}) failed: {e.strerror}", e.errno) from e


def stat(path: str | bytes) -> os.stat_result:
    """Fayl yo'li bo'yicha ma'lumot oladi."""
    if isinstance(path, str):
        path = path.encode()
    try:
        return os.stat(path)
    except OSError as e:
        raise IOError(f"stat({path!r}) failed: {e.strerror}", e.errno) from e


# ─── Utilities (Layer 3) ──────────────────────────────────────
def read_all(fd: int, chunk_size: int = 4096) -> bytes:
    """
    File descriptor oxirigacha o'qiydi (EOF gacha).
    
    Misol:
        fd = neox.open("/etc/hosts")
        content = neox.read_all(fd)
        neox.close(fd)
    """
    parts = []
    while True:
        chunk = read(fd, chunk_size)
        if not chunk:
            break
        parts.append(chunk)
    return b"".join(parts)


def write_all(fd: int, data: bytes) -> int:
    """
    Barcha data'ni yozadi (partial write'dan himoya qiladi).
    
    Qaytaradi:
        int — jami yozilgan bayt soni
    """
    if isinstance(data, str):
        data = data.encode()
    total = 0
    while total < len(data):
        n = write(fd, data[total:])
        if n == 0:
            raise IOError(f"write_all: yozish to'xtadi (total={total})")
        total += n
    return total


def println(text: str | bytes, fd: int = FD.STDOUT) -> int:
    """
    Matn + yangi qator yozadi (default: stdout).
    
    Misol:
        neox.println("Salom, dunyo!")
        neox.println(b"Hello", neox.FD.STDERR)
    """
    if isinstance(text, str):
        data = text.encode() + b"\n"
    elif isinstance(text, bytes):
        data = text + b"\n"
    else:
        data = str(text).encode() + b"\n"
    return write(fd, data)


def eprint(text: str | bytes) -> int:
    """Stderr ga yozadi."""
    return println(text, FD.STDERR)
