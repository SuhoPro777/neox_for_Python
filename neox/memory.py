"""
neox.memory
───────────
Layer 2/3 — Buffer va xotira yordamchilari.

Python'da haqiqiy manual memory management yo'q,
lekin bu modul bytearray/ctypes orqali
past darajali xotira operatsiyalarini simulyatsiya qiladi.
"""

import ctypes
import struct

from .errors import MemoryError, InvalidArgError


# ─── Allocation ──────────────────────────────────────────────
def alloc(size: int) -> bytearray:
    """
    Yangi buffer ajratadi (bytearray).
    
    Parametrlar:
        size : bayt soni (> 0)
    
    Qaytaradi:
        bytearray — nol bilan to'ldirilgan buffer
    
    Misol:
        buf = neox.alloc(1024)
    """
    if not isinstance(size, int) or size <= 0:
        raise InvalidArgError("size", size, "> 0 int")
    try:
        return bytearray(size)
    except MemoryError as e:
        raise MemoryError(f"alloc({size}) failed: xotira yetarli emas") from e


def alloc_c(size: int) -> ctypes.Array:
    """
    C-style raw buffer ajratadi (ctypes).
    Syscall'lar uchun kerak.
    
    Qaytaradi:
        ctypes.Array — raw C buffer
    """
    if not isinstance(size, int) or size <= 0:
        raise InvalidArgError("size", size, "> 0 int")
    return (ctypes.c_char * size)()


def free(buf) -> None:
    """
    Bufferni bo'shatadi.
    
    Python'da GC bor, shuning uchun bu no-op ga yaqin.
    Lekin explicit cleanup uchun ishlatiladi.
    
    Misol:
        buf = neox.alloc(1024)
        # ... ishlatish ...
        neox.free(buf)
    """
    if isinstance(buf, bytearray):
        buf.clear()
    elif isinstance(buf, ctypes.Array):
        ctypes.memset(buf, 0, ctypes.sizeof(buf))
    # Boshqa typelarda hech narsa qilmaydi (GC ishini qiladi)


# ─── Memory operations ───────────────────────────────────────
def memcpy(dst: bytearray, src: bytes | bytearray, size: int, 
           dst_offset: int = 0, src_offset: int = 0) -> int:
    """
    Xotirani nusxalaydi.
    
    Parametrlar:
        dst        : maqsad buffer (bytearray)
        src        : manba (bytes yoki bytearray)
        size       : ko'chiriladigan bayt soni
        dst_offset : maqsad boshlang'ich pozitsiya
        src_offset : manba boshlang'ich pozitsiya
    
    Qaytaradi:
        int — ko'chirilgan bayt soni
    
    Misol:
        dst = neox.alloc(100)
        neox.memcpy(dst, b"Hello", 5)
    """
    if not isinstance(dst, bytearray):
        raise InvalidArgError("dst", type(dst).__name__, "bytearray")

    src_data = src[src_offset:src_offset + size]
    actual = len(src_data)

    if dst_offset + actual > len(dst):
        raise MemoryError(
            f"memcpy: dst buffer kichik "
            f"(kerak: {dst_offset + actual}, bor: {len(dst)})"
        )

    dst[dst_offset:dst_offset + actual] = src_data
    return actual


def memset(buf: bytearray, value: int = 0, size: int = -1, offset: int = 0) -> int:
    """
    Bufferni belgilangan qiymat bilan to'ldiradi.
    
    Parametrlar:
        buf    : buffer (bytearray)
        value  : to'ldiruvchi bayt (0-255)
        size   : to'ldiriladigan bayt soni (-1 = hammasi)
        offset : boshlang'ich pozitsiya
    
    Qaytaradi:
        int — to'ldirilgan bayt soni
    """
    if not isinstance(buf, bytearray):
        raise InvalidArgError("buf", type(buf).__name__, "bytearray")
    if not 0 <= value <= 255:
        raise InvalidArgError("value", value, "0-255")

    if size < 0:
        size = len(buf) - offset

    end = offset + size
    if end > len(buf):
        raise MemoryError(f"memset: buffer chegarasidan chiqib ketdi")

    for i in range(offset, end):
        buf[i] = value

    return size


def memcmp(a: bytes | bytearray, b: bytes | bytearray, size: int = -1) -> int:
    """
    Ikki xotira blokini taqqoslaydi.
    
    Qaytaradi:
        0  — teng
        -1 — a < b
        1  — a > b
    """
    if size < 0:
        size = min(len(a), len(b))

    a_slice = a[:size]
    b_slice = b[:size]

    if a_slice == b_slice:
        return 0
    return -1 if a_slice < b_slice else 1


def memzero(buf: bytearray) -> None:
    """Bufferni nolga to'ldiradi (xavfsiz tozalash)."""
    memset(buf, 0)


# ─── Struct packing ──────────────────────────────────────────
def pack(fmt: str, *values) -> bytes:
    """
    Python struct.pack wrapper — binary data yaratish.
    
    Misol:
        data = neox.pack("<IH", 0xDEADBEEF, 42)
    """
    try:
        return struct.pack(fmt, *values)
    except struct.error as e:
        raise MemoryError(f"pack failed: {e}") from e


def unpack(fmt: str, data: bytes, offset: int = 0):
    """
    Binary data'dan qiymatlar olish.
    
    Misol:
        val, = neox.unpack("<I", data, 0)
    """
    size = struct.calcsize(fmt)
    try:
        return struct.unpack_from(fmt, data, offset)
    except struct.error as e:
        raise MemoryError(f"unpack failed: {e}") from e


def pack_into(fmt: str, buf: bytearray, offset: int, *values) -> None:
    """Buffer ichiga struct yozadi."""
    try:
        struct.pack_into(fmt, buf, offset, *values)
    except struct.error as e:
        raise MemoryError(f"pack_into failed: {e}") from e


# ─── Buffer utilities ─────────────────────────────────────────
def hexdump(data: bytes | bytearray, width: int = 16) -> str:
    """
    Ma'lumotni hex formatida ko'rsatadi (debug uchun).
    
    Misol:
        print(neox.hexdump(b"Hello, World!"))
        # 00000000  48 65 6c 6c 6f 2c 20 57  6f 72 6c 64 21        |Hello, World!|
    """
    lines = []
    for i in range(0, len(data), width):
        chunk = data[i:i + width]
        hex_part = " ".join(f"{b:02x}" for b in chunk)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"{i:08x}  {hex_part:<{width*3}}  |{ascii_part}|")
    return "\n".join(lines)


def sizeof(fmt: str) -> int:
    """Struct formatining bayt o'lchamini qaytaradi."""
    return struct.calcsize(fmt)


def view(buf: bytearray, offset: int = 0, size: int = -1) -> memoryview:
    """
    Bufferning bir qismiga memoryview qaytaradi (copy'siz).
    
    Misol:
        mv = neox.view(buf, 10, 20)
    """
    if size < 0:
        return memoryview(buf)[offset:]
    return memoryview(buf)[offset:offset + size]
