from pathlib import Path
from shutil import rmtree
from tempfile import mkdtemp
from threading import Lock, Timer

from .config import OUTPUT, TTL
from .errors import limit, require

guard = Lock()
active = {}
timers = {}


def schedule(root, delay):
    timer = Timer(delay, discard, (root,))
    timer.daemon = True
    timers[root] = timer
    timer.start()


def discard(root):
    with guard:
        if root not in active:
            return
        timer = timers.pop(root, None)
        if timer:
            timer.cancel()
        try:
            rmtree(root)
        except OSError:
            if root.exists():
                # A Windows download may hold the file open. Keep its reservation.
                schedule(root, 30)
                return
        del active[root]


def reserve():
    with guard:
        limit(len(active) < 16 and sum(active.values()) + OUTPUT <= 3 * OUTPUT)
        root = Path(mkdtemp(prefix="docforge-"))
        active[root] = OUTPUT
        return root


def retain(root, items):
    size = 0
    for item in items:
        p = item.path
        require(
            p.resolve().parent == root.resolve()
            and not p.is_symlink()
            and p.stat().st_size == item.size
            and p.suffix in (".xlsx", ".csv")
        )
        with p.open("rb") as stream:
            magic = b"PK\x03\x04" if p.suffix == ".xlsx" else b"\xef\xbb\xbf"
            require(stream.read(len(magic)) == magic)
        size += item.size
    limit(size <= OUTPUT)
    with guard:
        require(root in active and root not in timers)
        active[root] = size
        schedule(root, TTL)
