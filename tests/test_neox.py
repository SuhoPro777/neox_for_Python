"""
neox test suite
───────────────
Barcha asosiy funksiyalarni tekshiradi.
"""

import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import neox


# ═══════════════════════════════════════════════════════════════
# Constants
# ═══════════════════════════════════════════════════════════════

class TestConstants:
    def test_fd_values(self):
        assert neox.FD.STDIN  == 0
        assert neox.FD.STDOUT == 1
        assert neox.FD.STDERR == 2

    def test_open_flags(self):
        assert neox.O.RDONLY == 0
        assert neox.O.WRONLY == 1
        assert neox.O.RDWR   == 2

    def test_seek_values(self):
        assert neox.SEEK.SET == 0
        assert neox.SEEK.CUR == 1
        assert neox.SEEK.END == 2

    def test_sys_write_read(self):
        assert neox.SYS.WRITE == 1
        assert neox.SYS.READ  == 0
        assert neox.SYS.EXIT  == 60


# ═══════════════════════════════════════════════════════════════
# I/O
# ═══════════════════════════════════════════════════════════════

class TestIO:
    def test_open_close_existing(self):
        fd = neox.open("/etc/hostname", neox.O.RDONLY)
        assert fd >= 0
        ret = neox.close(fd)
        assert ret == 0

    def test_read(self):
        fd = neox.open("/etc/hostname", neox.O.RDONLY)
        data = neox.read(fd, 256)
        neox.close(fd)
        assert isinstance(data, bytes)
        assert len(data) > 0

    def test_write_read(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            path = f.name

        try:
            # Yozish
            fd = neox.open(path, neox.O.WRONLY | neox.O.CREAT | neox.O.TRUNC)
            n = neox.write(fd, b"Hello, neox!")
            assert n == 12
            neox.close(fd)

            # O'qish
            fd = neox.open(path, neox.O.RDONLY)
            data = neox.read(fd, 100)
            neox.close(fd)
            assert data == b"Hello, neox!"
        finally:
            os.unlink(path)

    def test_read_all(self):
        fd = neox.open("/etc/hostname", neox.O.RDONLY)
        data = neox.read_all(fd)
        neox.close(fd)
        assert len(data) > 0

    def test_write_all(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            path = f.name
        try:
            fd = neox.open(path, neox.O.WRONLY | neox.O.CREAT | neox.O.TRUNC)
            total = neox.write_all(fd, b"Hello" * 100)
            neox.close(fd)
            assert total == 500
        finally:
            os.unlink(path)

    def test_lseek(self):
        fd = neox.open("/etc/hostname", neox.O.RDONLY)
        pos = neox.lseek(fd, 0, neox.SEEK.END)
        assert pos > 0
        neox.lseek(fd, 0, neox.SEEK.SET)
        neox.close(fd)

    def test_pipe(self):
        r, w = neox.pipe()
        neox.write(w, b"test data")
        neox.close(w)
        data = neox.read(r, 100)
        neox.close(r)
        assert data == b"test data"

    def test_open_nonexistent_raises(self):
        with pytest.raises(neox.IOError):
            neox.open("/nonexistent/path/file.txt")

    def test_invalid_fd_raises(self):
        with pytest.raises((neox.InvalidArgError, neox.IOError)):
            neox.read(-1, 10)

    def test_println_to_stderr(self):
        # stderr ga yozish (exception bo'lmasligi kerak)
        n = neox.eprint(b"[test] neox eprint")
        assert n > 0

    def test_write_str(self):
        r, w = neox.pipe()
        neox.write(w, "Hello string")
        neox.close(w)
        data = neox.read(r, 100)
        neox.close(r)
        assert data == b"Hello string"

    def test_stat(self):
        st = neox.stat("/etc/hostname")
        assert st.st_size > 0

    def test_fstat(self):
        fd = neox.open("/etc/hostname", neox.O.RDONLY)
        st = neox.fstat(fd)
        neox.close(fd)
        assert st.st_size > 0

    def test_dup(self):
        fd = neox.open("/etc/hostname", neox.O.RDONLY)
        fd2 = neox.dup(fd)
        assert fd2 != fd
        neox.close(fd)
        # fd2 hali ishlamoqda
        data = neox.read(fd2, 10)
        neox.close(fd2)
        assert len(data) > 0


# ═══════════════════════════════════════════════════════════════
# Memory
# ═══════════════════════════════════════════════════════════════

class TestMemory:
    def test_alloc(self):
        buf = neox.alloc(1024)
        assert isinstance(buf, bytearray)
        assert len(buf) == 1024
        assert all(b == 0 for b in buf)

    def test_alloc_invalid(self):
        with pytest.raises(neox.InvalidArgError):
            neox.alloc(-1)
        with pytest.raises(neox.InvalidArgError):
            neox.alloc(0)

    def test_alloc_c(self):
        buf = neox.alloc_c(64)
        assert len(buf) == 64

    def test_free(self):
        buf = neox.alloc(100)
        neox.free(buf)
        assert all(b == 0 for b in buf)

    def test_memcpy(self):
        dst = neox.alloc(20)
        n = neox.memcpy(dst, b"Hello, neox!", 12)
        assert n == 12
        assert bytes(dst[:12]) == b"Hello, neox!"

    def test_memcpy_with_offset(self):
        dst = neox.alloc(20)
        neox.memcpy(dst, b"World", 5, dst_offset=6)
        assert bytes(dst[6:11]) == b"World"

    def test_memset(self):
        buf = neox.alloc(10)
        neox.memset(buf, 0xFF)
        assert all(b == 0xFF for b in buf)

    def test_memset_partial(self):
        buf = neox.alloc(10)
        neox.memset(buf, 0xAB, size=5, offset=2)
        assert all(b == 0 for b in buf[:2])
        assert all(b == 0xAB for b in buf[2:7])

    def test_memcmp(self):
        a = b"Hello"
        b = b"Hello"
        c = b"World"
        assert neox.memcmp(a, b) == 0
        assert neox.memcmp(a, c) != 0

    def test_memzero(self):
        buf = bytearray(b"\xFF" * 10)
        neox.memzero(buf)
        assert all(b == 0 for b in buf)

    def test_pack_unpack(self):
        data = neox.pack("<IH", 0xDEADBEEF, 42)
        val1, val2 = neox.unpack("<IH", data)
        assert val1 == 0xDEADBEEF
        assert val2 == 42

    def test_pack_into(self):
        buf = neox.alloc(10)
        neox.pack_into("<I", buf, 2, 0x12345678)
        val, = neox.unpack("<I", bytes(buf), 2)
        assert val == 0x12345678

    def test_hexdump(self):
        result = neox.hexdump(b"Hello")
        assert "48" in result  # H = 0x48
        assert "Hello" in result

    def test_sizeof(self):
        assert neox.sizeof("<I") == 4
        assert neox.sizeof("<H") == 2
        assert neox.sizeof("<Q") == 8

    def test_view(self):
        buf = bytearray(b"Hello, World!")
        mv = neox.view(buf, 7, 5)
        assert bytes(mv) == b"World"


# ═══════════════════════════════════════════════════════════════
# Process
# ═══════════════════════════════════════════════════════════════

class TestProcess:
    def test_getpid(self):
        pid = neox.getpid()
        assert isinstance(pid, int)
        assert pid > 0
        assert pid == os.getpid()

    def test_getppid(self):
        ppid = neox.getppid()
        assert isinstance(ppid, int)
        assert ppid > 0

    def test_getuid(self):
        uid = neox.getuid()
        assert isinstance(uid, int)
        assert uid >= 0

    def test_gethostname(self):
        hostname = neox.gethostname()
        assert isinstance(hostname, bytes)
        assert len(hostname) > 0

    def test_sleep(self):
        t0 = neox.clock_ms()
        neox.sleep(50)
        t1 = neox.clock_ms()
        assert (t1 - t0) >= 40  # kamida 40ms

    def test_sleep_invalid(self):
        with pytest.raises(neox.InvalidArgError):
            neox.sleep(-1)

    def test_clock_ns(self):
        t1 = neox.clock_ns()
        t2 = neox.clock_ns()
        assert t2 >= t1

    def test_clock_ms(self):
        t = neox.clock_ms()
        assert isinstance(t, float)
        assert t > 0

    def test_timestamp(self):
        ts = neox.timestamp()
        assert isinstance(ts, float)
        assert ts > 1_000_000_000  # 2001 yildan keyin

    def test_getenv(self):
        home = neox.getenv("HOME")
        assert isinstance(home, str)

    def test_getenv_default(self):
        val = neox.getenv("NEOX_TEST_MISSING_VAR_12345", "default_val")
        assert val == "default_val"

    def test_setenv_unsetenv(self):
        neox.setenv("NEOX_TEST_VAR", "test_value_123")
        assert neox.getenv("NEOX_TEST_VAR") == "test_value_123"
        neox.unsetenv("NEOX_TEST_VAR")
        assert neox.getenv("NEOX_TEST_VAR") == ""

    def test_environ(self):
        env = neox.environ()
        assert isinstance(env, dict)
        assert len(env) > 0

    def test_spawn(self):
        code, out, err = neox.spawn(["echo", "hello"], capture=True)
        assert code == 0
        assert out.strip() == b"hello"

    def test_spawn_with_capture(self):
        code, out, err = neox.spawn(
            ["python3", "-c", "import sys; sys.stdout.write('neox')"],
            capture=True
        )
        assert code == 0
        assert b"neox" in out

    def test_spawn_exit_code(self):
        code, _, _ = neox.spawn(["python3", "-c", "import sys; sys.exit(42)"])
        assert code == 42

    def test_kill_invalid_pid(self):
        # Mavjud bo'lmagan PID'ga — 0 qaytarishi kerak (ProcessLookupError)
        ret = neox.kill(9999999, neox.SIG.CONT)
        assert ret == -1

    @pytest.mark.skipif(sys.platform == "win32", reason="Unix only")
    def test_fork_and_wait(self):
        pid = neox.fork()
        if pid == 0:
            # Child
            neox._exit(7)
        else:
            # Parent
            _, status = neox.wait(pid)
            code = neox.exit_status(status)
            assert code == 7


# ═══════════════════════════════════════════════════════════════
# Errors
# ═══════════════════════════════════════════════════════════════

class TestErrors:
    def test_check_positive(self):
        assert neox.check(5) == 5

    def test_check_negative_raises(self):
        with pytest.raises(neox.SyscallError):
            neox.check(-22, 1)

    def test_check_no_exc(self):
        ret = neox.check(-22, 1, exc=False)
        assert ret == -22

    def test_ok(self):
        assert neox.ok(0) is True
        assert neox.ok(5) is True
        assert neox.ok(-1) is False

    def test_errno_from(self):
        assert neox.errno_from(-22) == 22
        assert neox.errno_from(0) == 0

    def test_strerror(self):
        msg = neox.strerror(2)  # ENOENT
        assert "No such file" in msg or len(msg) > 0

    def test_neox_error_repr(self):
        e = neox.NeoxError("test", code=-1)
        assert "NeoxError" in repr(e)

    def test_invalid_arg_error(self):
        e = neox.InvalidArgError("size", -1, "> 0")
        assert "size" in str(e)

    def test_syscall_error(self):
        e = neox.SyscallError(1, -22)
        assert "22" in str(e)


# ═══════════════════════════════════════════════════════════════
# Platform
# ═══════════════════════════════════════════════════════════════

class TestPlatform:
    def test_supported(self):
        result = neox.supported()
        assert isinstance(result, bool)

    def test_platform_info(self):
        info = neox.platform_info()
        assert "os" in info
        assert "arch" in info
        assert "bits" in info

    def test_version(self):
        assert neox.__version__ == "0.1.0"
