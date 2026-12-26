from pathlib import Path
from shutil import rmtree
from tempfile import mkdtemp
from threading import Lock, Timer

from .config import OUTPUT, TTL
from .errors import limit, require

guard = Lock()
active = {}


def discard(root):
    with guard:
        if active.pop(root, None) is not None:
            rmtree(root, ignore_errors=True)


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
        active[root] = size
    timer = Timer(TTL, discard, (root,))
    timer.daemon = True
    timer.start()
