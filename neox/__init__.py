"""
neox — minimal, past darajali Python system toolkit
====================================================

Maqsad:
    OS syscall'larni soddalashtirish
    Python'ni "C ga yaqinroq" qilish
    Minimal, tez va aniq API berish

Arxitektura:
    User Code → neox API → Python (os, ctypes) → OS Kernel

Falsafa:
    ❌ YO'Q: framework, OOP, yashirin logika, auto memory
    ✅ BOR:  explicit control, minimal API, predictable behavior

Qo'llanish:
    import neox

    fd = neox.open("/etc/hostname")
    data = neox.read(fd, 256)
    neox.close(fd)
    neox.println(data)

    # Yoki to'g'ridan-to'g'ri syscall:
    neox.syscall(neox.SYS.WRITE, 1, b"Hello\\n", 6)
"""

__version__ = "0.1.0"
__author__  = "neox contributors"
__license__ = "MIT"

# ─── Submodullar ─────────────────────────────────────────────
from . import syscall as _syscall_mod
from . import io      as _io_mod
from . import memory  as _memory_mod
from . import process as _process_mod
from . import errors  as _errors_mod

# ─── Constants (to'g'ridan-to'g'ri) ─────────────────────────
from .const import (
    SYS,        # syscall raqamlari
    SYS_MACOS,  # macOS syscall raqamlari
    O,          # open flags
    FD,         # standart file descriptorlar
    SEEK,       # lseek whence
    SIG,        # signal raqamlari
    PROT,       # mmap protection
    MAP,        # mmap flags
    E,          # errno kodlari
    IS_LINUX,
    IS_MACOS,
    ARCH,
)

# ─── Error types ─────────────────────────────────────────────
from .errors import (
    NeoxError,
    SyscallError,
    IOError,
    MemoryError,
    ProcessError,
    InvalidArgError,
    check,
    ok,
    strerror,
    errno_from,
)

# ─── Layer 1: Raw syscall ────────────────────────────────────
from .syscall import (
    syscall,
    syscall_check,
    make_buffer,
    buffer_to_bytes,
    ptr,
    platform_info,
    supported,
)

# ─── Layer 2: I/O wrappers ───────────────────────────────────
from .io import (
    open,
    close,
    read,
    write,
    lseek,
    pipe,
    dup,
    dup2,
    fstat,
    stat,
    # Layer 3 utilities
    read_all,
    write_all,
    println,
    eprint,
)

# ─── Layer 2: Process wrappers ───────────────────────────────
from .process import (
    getpid,
    getppid,
    getuid,
    getgid,
    gethostname,
    exit,
    _exit,
    sleep,
    sleep_us,
    sleep_ns,
    fork,
    wait,
    exit_status,
    kill,
    signal_handler,
    ignore_signal,
    default_signal,
    execv,
    execve,
    spawn,
    getenv,
    setenv,
    unsetenv,
    environ,
    clock_ns,
    clock_ms,
    timestamp,
)

# ─── Layer 2/3: Memory utils ─────────────────────────────────
from .memory import (
    alloc,
    alloc_c,
    free,
    memcpy,
    memset,
    memcmp,
    memzero,
    pack,
    unpack,
    pack_into,
    hexdump,
    sizeof,
    view,
)

# ─── Public API ro'yxati ──────────────────────────────────────
__all__ = [
    # Meta
    "__version__",

    # Constants
    "SYS", "SYS_MACOS", "O", "FD", "SEEK", "SIG", "PROT", "MAP", "E",
    "IS_LINUX", "IS_MACOS", "ARCH",

    # Errors
    "NeoxError", "SyscallError", "IOError", "MemoryError",
    "ProcessError", "InvalidArgError",
    "check", "ok", "strerror", "errno_from",

    # Syscall (Layer 1)
    "syscall", "syscall_check", "make_buffer", "buffer_to_bytes",
    "ptr", "platform_info", "supported",

    # I/O (Layer 2+3)
    "open", "close", "read", "write", "lseek", "pipe",
    "dup", "dup2", "fstat", "stat",
    "read_all", "write_all", "println", "eprint",

    # Process (Layer 2+3)
    "getpid", "getppid", "getuid", "getgid", "gethostname",
    "exit", "_exit", "sleep", "sleep_us", "sleep_ns",
    "fork", "wait", "exit_status",
    "kill", "signal_handler", "ignore_signal", "default_signal",
    "execv", "execve", "spawn",
    "getenv", "setenv", "unsetenv", "environ",
    "clock_ns", "clock_ms", "timestamp",

    # Memory (Layer 2+3)
    "alloc", "alloc_c", "free",
    "memcpy", "memset", "memcmp", "memzero",
    "pack", "unpack", "pack_into",
    "hexdump", "sizeof", "view",
]
