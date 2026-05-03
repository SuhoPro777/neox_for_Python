"""
neox.process
────────────
Layer 2 — Process boshqaruvi.
os moduli ustidagi minimal wrapper.
"""

import os
import sys
import time
import signal
import subprocess

from .const import SIG
from .errors import ProcessError, InvalidArgError


# ─── Basic process info ──────────────────────────────────────
def getpid() -> int:
    """Joriy process ID'sini qaytaradi."""
    return os.getpid()


def getppid() -> int:
    """Ota process ID'sini qaytaradi."""
    return os.getppid()


def getuid() -> int:
    """Joriy user ID'sini qaytaradi (Unix only)."""
    if sys.platform == "win32":
        raise ProcessError("getuid: Windows'da qo'llab-quvvatlanmaydi")
    return os.getuid()


def getgid() -> int:
    """Joriy group ID'sini qaytaradi (Unix only)."""
    if sys.platform == "win32":
        raise ProcessError("getgid: Windows'da qo'llab-quvvatlanmaydi")
    return os.getgid()


def gethostname() -> bytes:
    """Hostname'ni bytes sifatida qaytaradi."""
    import socket
    return socket.gethostname().encode()


# ─── Exit ────────────────────────────────────────────────────
def exit(code: int = 0) -> None:
    """
    Processni to'xtatadi.
    
    Parametrlar:
        code : chiqish kodi (0 = muvaffaqiyatli)
    
    Bu funksiya qaytmaydi.
    """
    if not isinstance(code, int):
        raise InvalidArgError("code", code, "int")
    sys.exit(code)


def _exit(code: int = 0) -> None:
    """
    Processni darhol to'xtatadi (cleanup yo'q).
    os._exit() — fork'dan keyin child'da ishlatiladi.
    """
    os._exit(code)


# ─── Sleep ───────────────────────────────────────────────────
def sleep(ms: int) -> None:
    """
    Millisekundlarda uxlaydi.
    
    Parametrlar:
        ms : millisekund soni
    
    Misol:
        neox.sleep(500)   # 0.5 sekund
        neox.sleep(1000)  # 1 sekund
    """
    if not isinstance(ms, int) or ms < 0:
        raise InvalidArgError("ms", ms, ">= 0 int (millisekund)")
    time.sleep(ms / 1000.0)


def sleep_us(us: int) -> None:
    """Mikrosekundlarda uxlaydi."""
    if not isinstance(us, int) or us < 0:
        raise InvalidArgError("us", us, ">= 0 int (mikrosekund)")
    time.sleep(us / 1_000_000.0)


def sleep_ns(ns: int) -> None:
    """Nanosekundlarda uxlaydi (Python 3.11+ aniqlik)."""
    if not isinstance(ns, int) or ns < 0:
        raise InvalidArgError("ns", ns, ">= 0 int (nanosekund)")
    time.sleep(ns / 1_000_000_000.0)


# ─── Fork ────────────────────────────────────────────────────
def fork() -> int:
    """
    Processni fork qiladi (Unix only).
    
    Qaytaradi:
        0        — child process
        > 0      — parent process (child PID)
        -1       — xato
    
    Misol:
        pid = neox.fork()
        if pid == 0:
            # Child
            neox._exit(0)
        else:
            # Parent
            neox.wait(pid)
    """
    if sys.platform == "win32":
        raise ProcessError("fork: Windows'da qo'llab-quvvatlanmaydi")
    try:
        return os.fork()
    except OSError as e:
        raise ProcessError(f"fork() failed: {e.strerror}", e.errno) from e


def wait(pid: int = -1, options: int = 0) -> tuple[int, int]:
    """
    Child process'ni kutadi.
    
    Parametrlar:
        pid     : kutilayotgan PID (-1 = istalgan child)
        options : waitpid options (odatda 0)
    
    Qaytaradi:
        (pid, status) — tuple
    
    Misol:
        pid, status = neox.wait(child_pid)
        exit_code = neox.exit_status(status)
    """
    if sys.platform == "win32":
        raise ProcessError("wait: Windows'da qo'llab-quvvatlanmaydi")
    try:
        return os.waitpid(pid, options)
    except ChildProcessError as e:
        raise ProcessError(f"wait({pid}) failed: {e.strerror}") from e


def exit_status(status: int) -> int:
    """
    waitpid status'idan chiqish kodini oladi.
    
    Misol:
        _, status = neox.wait(pid)
        code = neox.exit_status(status)
    """
    if os.WIFEXITED(status):
        return os.WEXITSTATUS(status)
    elif os.WIFSIGNALED(status):
        return -os.WTERMSIG(status)
    return -1


# ─── Signal ──────────────────────────────────────────────────
def kill(pid: int, sig: int = SIG.TERM) -> int:
    """
    Processga signal yuboradi.
    
    Parametrlar:
        pid : maqsad process ID
        sig : signal raqami (SIG.* dan)
    
    Qaytaradi:
        0  — muvaffaqiyatli
        -1 — xato
    
    Misol:
        neox.kill(pid, neox.SIG.KILL)  # SIGKILL
        neox.kill(pid, neox.SIG.TERM)  # SIGTERM
    """
    try:
        os.kill(pid, sig)
        return 0
    except ProcessLookupError:
        return -1
    except PermissionError as e:
        raise ProcessError(f"kill({pid}, {sig}) failed: ruxsat yo'q") from e


def signal_handler(sig: int, handler) -> None:
    """
    Signal handler o'rnatadi.
    
    Misol:
        def on_sigterm(sig, frame):
            neox.exit(0)
        
        neox.signal_handler(neox.SIG.TERM, on_sigterm)
    """
    signal.signal(sig, handler)


def ignore_signal(sig: int) -> None:
    """Signalni e'tiborsiz qoldiradi."""
    signal.signal(sig, signal.SIG_IGN)


def default_signal(sig: int) -> None:
    """Signalning default xatti-harakatini tiklaydi."""
    signal.signal(sig, signal.SIG_DFL)


# ─── Exec ────────────────────────────────────────────────────
def execv(path: str, args: list[str]) -> None:
    """
    Joriy processni yangi dastur bilan almashtiradi.
    Muvaffaqiyatli bo'lsa qaytmaydi.
    
    Misol:
        neox.execv("/bin/ls", ["ls", "-la"])
    """
    try:
        os.execv(path, args)
    except OSError as e:
        raise ProcessError(f"execv({path!r}) failed: {e.strerror}") from e


def execve(path: str, args: list[str], env: dict[str, str]) -> None:
    """execv + environment variables."""
    try:
        os.execve(path, args, env)
    except OSError as e:
        raise ProcessError(f"execve({path!r}) failed: {e.strerror}") from e


# ─── Spawn ───────────────────────────────────────────────────
def spawn(cmd: list[str], *, capture: bool = False, env: dict = None) -> tuple[int, bytes, bytes]:
    """
    Yangi process ishga tushiradi va natijasini qaytaradi.
    
    Parametrlar:
        cmd     : buyruq va argumentlar ro'yxati
        capture : stdout/stderr ni tutib olish
        env     : environment variables (None = meros)
    
    Qaytaradi:
        (exit_code, stdout, stderr) — tuple
    
    Misol:
        code, out, err = neox.spawn(["ls", "-la"])
        code, out, err = neox.spawn(["cat", "/etc/hosts"], capture=True)
    """
    if not cmd:
        raise InvalidArgError("cmd", cmd, "bo'sh bo'lmagan list")

    try:
        result = subprocess.run(
            cmd,
            capture_output=capture,
            env=env,
        )
        stdout = result.stdout or b""
        stderr = result.stderr or b""
        return result.returncode, stdout, stderr
    except FileNotFoundError as e:
        raise ProcessError(f"spawn: buyruq topilmadi: {cmd[0]!r}") from e
    except OSError as e:
        raise ProcessError(f"spawn({cmd}) failed: {e.strerror}") from e


# ─── Environment ─────────────────────────────────────────────
def getenv(key: str, default: str = "") -> str:
    """Environment variable'ni oladi."""
    return os.environ.get(key, default)


def setenv(key: str, value: str) -> None:
    """Environment variable'ni o'rnatadi."""
    os.environ[key] = value


def unsetenv(key: str) -> None:
    """Environment variable'ni o'chiradi."""
    os.environ.pop(key, None)


def environ() -> dict[str, str]:
    """Barcha environment variable'larni dict sifatida qaytaradi."""
    return dict(os.environ)


# ─── Time ────────────────────────────────────────────────────
def clock_ns() -> int:
    """Monotonic clock (nanosekund). Vaqt o'lchash uchun."""
    return time.monotonic_ns()


def clock_ms() -> float:
    """Monotonic clock (millisekund)."""
    return time.monotonic() * 1000


def timestamp() -> float:
    """Unix timestamp (sekund, float)."""
    return time.time()
