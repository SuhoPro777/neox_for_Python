"""
neox.const
──────────
Linux x86_64 syscall raqamlari va flaglar.
Faqat to'g'ridan-to'g'ri qiymatlar — hech qanday logika yo'q.
"""

import sys
import platform

# ─── Platform ───────────────────────────────────────────────
ARCH = platform.machine()
IS_64BIT = sys.maxsize > 2**32
IS_LINUX = sys.platform.startswith("linux")
IS_MACOS = sys.platform == "darwin"

# ─── Linux x86_64 Syscall raqamlari ─────────────────────────
class SYS:
    # I/O
    READ    = 0
    WRITE   = 1
    OPEN    = 2
    CLOSE   = 3
    STAT    = 4
    FSTAT   = 5
    LSEEK   = 8
    MMAP    = 9
    MUNMAP  = 11
    PIPE    = 22
    DUP     = 32
    DUP2    = 33

    # Process
    GETPID  = 39
    FORK    = 57
    EXECVE  = 59
    EXIT    = 60
    WAIT4   = 61
    KILL    = 62
    GETPPID = 110
    NANOSLEEP = 35

    # Network (future)
    SOCKET  = 41
    CONNECT = 42
    ACCEPT  = 43
    SENDTO  = 44
    RECVFROM = 45
    BIND    = 49
    LISTEN  = 50

# ─── macOS x86_64 Syscall raqamlari ─────────────────────────
class SYS_MACOS:
    READ    = 0x2000003
    WRITE   = 0x2000004
    OPEN    = 0x2000005
    CLOSE   = 0x2000006
    EXIT    = 0x2000001
    GETPID  = 0x2000014

# ─── Open flags ─────────────────────────────────────────────
class O:
    RDONLY   = 0
    WRONLY   = 1
    RDWR     = 2
    CREAT    = 0o100
    TRUNC    = 0o1000
    APPEND   = 0o2000
    NONBLOCK = 0o4000
    CLOEXEC  = 0o2000000

# ─── Standart file descriptorlar ────────────────────────────
class FD:
    STDIN  = 0
    STDOUT = 1
    STDERR = 2

# ─── Seek whence ─────────────────────────────────────────────
class SEEK:
    SET = 0   # boshidan
    CUR = 1   # hozirgi joydan
    END = 2   # oxiridan

# ─── Signal raqamlari ────────────────────────────────────────
class SIG:
    HUP  = 1
    INT  = 2
    QUIT = 3
    KILL = 9
    TERM = 15
    STOP = 19
    CONT = 18

# ─── mmap prot flags ─────────────────────────────────────────
class PROT:
    NONE  = 0
    READ  = 1
    WRITE = 2
    EXEC  = 4

# ─── mmap map flags ──────────────────────────────────────────
class MAP:
    SHARED    = 1
    PRIVATE   = 2
    ANONYMOUS = 0x20
    FIXED     = 0x10

# ─── Errno kodlari ───────────────────────────────────────────
class E:
    PERM    = 1    # Operation not permitted
    NOENT   = 2    # No such file or directory
    INTR    = 4    # Interrupted system call
    IO      = 5    # I/O error
    BADF    = 9    # Bad file descriptor
    AGAIN   = 11   # Try again
    NOMEM   = 12   # Out of memory
    ACCES   = 13   # Permission denied
    FAULT   = 14   # Bad address
    BUSY    = 16   # Device or resource busy
    EXIST   = 17   # File exists
    NODEV   = 19   # No such device
    NOTDIR  = 20   # Not a directory
    ISDIR   = 21   # Is a directory
    INVAL   = 22   # Invalid argument
    NFILE   = 23   # File table overflow
    MFILE   = 24   # Too many open files
    NOSPC   = 28   # No space left on device
    PIPE    = 32   # Broken pipe
    RANGE   = 34   # Math result not representable
    WOULDBLOCK = 11  # EAGAIN alias
