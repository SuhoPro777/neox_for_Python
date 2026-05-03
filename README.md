# neox

**Minimal, past darajali Python system toolkit — syscall'larga yaqin API**

```bash
pip install neox
```

---

## Nima bu?

`neox` — Python uchun minimal, low-level system toolkit.

| ❌ YO'Q | ✅ BOR |
|--------|-------|
| Framework | Explicit control |
| OOP architecture | Minimal API |
| Yashirin logika | Syscall darajasiga yaqinlik |
| Auto memory management | Predictable behavior |

---

## Arxitektura

```
User Code
   ↓
neox API          ← siz ishlatadiganingiz
   ↓
Python (os, ctypes)
   ↓
OS Kernel (syscall)
```

**3 ta layer:**

- **Layer 1** — Raw syscall: `neox.syscall(num, *args)`
- **Layer 2** — Wrappers: `neox.write()`, `neox.read()`, `neox.fork()`
- **Layer 3** — Utilities: `neox.println()`, `neox.read_all()`, `neox.hexdump()`

---

## O'rnatish

```bash
pip install neox
```

Yoki manba kodidan:

```bash
git clone https://github.com/yourusername/neox
cd neox
pip install -e .
```

---

## Tezkor boshlanish

### I/O

```python
import neox

# Fayl o'qish
fd = neox.open("/etc/hostname", neox.O.RDONLY)
data = neox.read(fd, 256)
neox.close(fd)
print(data)

# Fayl yozish
fd = neox.open("output.txt", neox.O.WRONLY | neox.O.CREAT | neox.O.TRUNC)
neox.write(fd, b"Hello, neox!\n")
neox.close(fd)

# Stdout ga chiqarish
neox.println("Salom, dunyo!")
neox.eprint(b"Error: something failed")

# Pipe
r, w = neox.pipe()
neox.write(w, b"data")
neox.close(w)
result = neox.read(r, 100)
neox.close(r)
```

### Process

```python
import neox

# PID
pid = neox.getpid()
ppid = neox.getppid()

# Sleep (millisekund)
neox.sleep(500)   # 0.5 sekund
neox.sleep(1000)  # 1 sekund

# Buyruq ishga tushirish
code, out, err = neox.spawn(["ls", "-la"], capture=True)
print(out.decode())

# Environment
home = neox.getenv("HOME")
neox.setenv("MY_VAR", "value")

# Fork
pid = neox.fork()
if pid == 0:
    # Child process
    neox._exit(0)
else:
    # Parent process
    _, status = neox.wait(pid)
    print(f"Child exit code: {neox.exit_status(status)}")
```

### Memory

```python
import neox

# Buffer ajratish
buf = neox.alloc(1024)

# Nusxalash
neox.memcpy(buf, b"Hello", 5)

# To'ldirish
neox.memset(buf, 0xFF, size=10)

# Binary packing
data = neox.pack("<IH", 0xDEADBEEF, 42)
val1, val2 = neox.unpack("<IH", data)

# Hex ko'rish (debug)
print(neox.hexdump(b"Hello, World!"))
# 00000000  48 65 6c 6c 6f 2c 20 57  6f 72 6c 64 21        |Hello, World!|

# Tozalash
neox.free(buf)
```

### Raw Syscall (Layer 1)

```python
import neox

# To'g'ridan-to'g'ri syscall
# write(1, b"Hello\n", 6)
neox.syscall(neox.SYS.WRITE, 1, b"Hello\n", 6)

# Xato tekshiruv bilan
ret = neox.syscall_check(neox.SYS.GETPID)
```

### Error handling

```python
import neox

# Return code bilan
ret = neox.check(some_retcode, exc=False)
if not neox.ok(ret):
    print(f"Xato: {neox.strerror(neox.errno_from(ret))}")

# Exception bilan
try:
    fd = neox.open("/nonexistent/file")
except neox.IOError as e:
    print(f"Fayl ochilmadi: {e}")
except neox.NeoxError as e:
    print(f"neox xatosi: {e} (kod: {e.code})")
```

---

## API ro'yxati

### Constants

| Ob'ekt | Tarkib |
|--------|--------|
| `neox.SYS` | `READ=0, WRITE=1, OPEN=2, EXIT=60, GETPID=39, ...` |
| `neox.O`   | `RDONLY=0, WRONLY=1, RDWR=2, CREAT, TRUNC, APPEND, ...` |
| `neox.FD`  | `STDIN=0, STDOUT=1, STDERR=2` |
| `neox.SEEK`| `SET=0, CUR=1, END=2` |
| `neox.SIG` | `HUP=1, INT=2, KILL=9, TERM=15, ...` |
| `neox.E`   | `PERM=1, NOENT=2, BADF=9, NOMEM=12, INVAL=22, ...` |

### I/O

```python
neox.open(path, flags=O.RDONLY, mode=0o644) -> int
neox.close(fd) -> int
neox.read(fd, size) -> bytes
neox.write(fd, data) -> int
neox.lseek(fd, offset, whence=SEEK.SET) -> int
neox.pipe() -> (read_fd, write_fd)
neox.dup(fd) -> int
neox.dup2(fd, fd2) -> int
neox.stat(path) -> os.stat_result
neox.fstat(fd) -> os.stat_result
# Layer 3:
neox.read_all(fd, chunk_size=4096) -> bytes
neox.write_all(fd, data) -> int
neox.println(text, fd=FD.STDOUT) -> int
neox.eprint(text) -> int
```

### Process

```python
neox.getpid() -> int
neox.getppid() -> int
neox.getuid() -> int
neox.getgid() -> int
neox.gethostname() -> bytes
neox.exit(code=0) -> None
neox._exit(code=0) -> None
neox.sleep(ms) -> None
neox.sleep_us(us) -> None
neox.sleep_ns(ns) -> None
neox.fork() -> int
neox.wait(pid=-1) -> (pid, status)
neox.exit_status(status) -> int
neox.kill(pid, sig=SIG.TERM) -> int
neox.signal_handler(sig, handler) -> None
neox.execv(path, args) -> None
neox.spawn(cmd, *, capture=False, env=None) -> (code, stdout, stderr)
neox.getenv(key, default="") -> str
neox.setenv(key, value) -> None
neox.environ() -> dict
neox.clock_ns() -> int
neox.clock_ms() -> float
neox.timestamp() -> float
```

### Memory

```python
neox.alloc(size) -> bytearray
neox.alloc_c(size) -> ctypes.Array
neox.free(buf) -> None
neox.memcpy(dst, src, size, dst_offset=0, src_offset=0) -> int
neox.memset(buf, value=0, size=-1, offset=0) -> int
neox.memcmp(a, b, size=-1) -> int
neox.memzero(buf) -> None
neox.pack(fmt, *values) -> bytes
neox.unpack(fmt, data, offset=0) -> tuple
neox.pack_into(fmt, buf, offset, *values) -> None
neox.hexdump(data, width=16) -> str
neox.sizeof(fmt) -> int
neox.view(buf, offset=0, size=-1) -> memoryview
```

### Syscall (Layer 1)

```python
neox.syscall(num, *args) -> int
neox.syscall_check(num, *args) -> int
neox.make_buffer(size) -> ctypes.Array
neox.buffer_to_bytes(buf, n) -> bytes
neox.ptr(buf) -> int
neox.platform_info() -> dict
neox.supported() -> bool
```

---

## Platformlar

| Platform | Holat |
|----------|-------|
| Linux x86_64 | ✅ To'liq |
| macOS x86_64/ARM | ✅ To'liq |
| Windows | ❌ Qo'llab-quvvatlanmaydi |

---

## Testlar

```bash
pip install pytest
pytest tests/ -v
```

---

## Litsenziya

MIT

---

## Falsafa

> neox — bu framework emas. Bu — qurol.  
> Har bir funksiya bir ish qiladi. Aniq. Tez. Predictable.
