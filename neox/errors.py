"""
neox.errors
───────────
Minimal error handling.
Return code + optional exception — ikkalasi ham bor.
"""

from .const import E


# ─── Base exception ──────────────────────────────────────────
class NeoxError(Exception):
    """Barcha neox xatoliklari uchun asosiy klass."""
    def __init__(self, msg: str, code: int = -1):
        super().__init__(msg)
        self.code = code

    def __repr__(self):
        return f"NeoxError(code={self.code}, msg={str(self)!r})"


# ─── Specific errors ─────────────────────────────────────────
class SyscallError(NeoxError):
    """Syscall muvaffaqiyatsiz tugadi."""
    def __init__(self, syscall_num: int, retcode: int):
        self.syscall_num = syscall_num
        self.retcode = retcode
        errno = -retcode if retcode < 0 else retcode
        msg = f"syscall({syscall_num}) failed: errno={errno} [{_errno_name(errno)}]"
        super().__init__(msg, code=retcode)


class IOError(NeoxError):
    """File descriptor yoki I/O xatoligi."""
    pass


class MemoryError(NeoxError):
    """Xotira ajratish xatoligi."""
    pass


class ProcessError(NeoxError):
    """Process operatsiyasi xatoligi."""
    pass


class InvalidArgError(NeoxError):
    """Noto'g'ri argument."""
    def __init__(self, param: str, value=None, expected: str = ""):
        msg = f"Invalid argument: {param!r}"
        if value is not None:
            msg += f" = {value!r}"
        if expected:
            msg += f" (expected: {expected})"
        super().__init__(msg, code=E.INVAL)


# ─── Errno nomi ──────────────────────────────────────────────
_ERRNO_NAMES = {
    E.PERM:   "EPERM",
    E.NOENT:  "ENOENT",
    E.INTR:   "EINTR",
    E.IO:     "EIO",
    E.BADF:   "EBADF",
    E.AGAIN:  "EAGAIN",
    E.NOMEM:  "ENOMEM",
    E.ACCES:  "EACCES",
    E.FAULT:  "EFAULT",
    E.BUSY:   "EBUSY",
    E.EXIST:  "EEXIST",
    E.INVAL:  "EINVAL",
    E.NOSPC:  "ENOSPC",
    E.PIPE:   "EPIPE",
}

def _errno_name(errno: int) -> str:
    return _ERRNO_NAMES.get(errno, f"EUNKNOWN({errno})")


# ─── Yordamchi funksiyalar ───────────────────────────────────
def check(retcode: int, syscall_num: int = -1, *, exc: bool = True) -> int:
    """
    Syscall return code'ni tekshiradi.
    
    retcode < 0  → xato
    exc=True     → exception raise qiladi
    exc=False    → retcode'ni qaytaradi (manfiy = xato)
    
    Misol:
        fd = check(neox.syscall(SYS.OPEN, path, flags), SYS.OPEN)
    """
    if retcode < 0:
        if exc:
            raise SyscallError(syscall_num, retcode)
        return retcode
    return retcode


def ok(retcode: int) -> bool:
    """Syscall muvaffaqiyatli bo'lganini tekshiradi."""
    return retcode >= 0


def errno_from(retcode: int) -> int:
    """Manfiy return code'dan errno olish."""
    return -retcode if retcode < 0 else 0


def strerror(errno: int) -> str:
    """Errno raqamidan xabar matni."""
    import os
    try:
        return os.strerror(errno)
    except Exception:
        return f"Unknown error {errno}"
