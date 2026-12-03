"""Advisory writer lock used by all journal-mutating commands."""
import contextlib
import os

try:
    import fcntl
except ImportError:
    fcntl = None

try:
    import msvcrt
except ImportError:
    msvcrt = None


@contextlib.contextmanager
def writer_lock(path):
    fd = os.open(path + ".lock", os.O_CREAT | os.O_RDWR, 0o644)
    try:
        if fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_EX)
        elif msvcrt is not None:
            if os.fstat(fd).st_size == 0:
                os.ftruncate(fd, 1)
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
        yield
    finally:
        if fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_UN)
        elif msvcrt is not None:
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        os.close(fd)
