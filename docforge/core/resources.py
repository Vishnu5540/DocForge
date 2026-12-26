from pathlib import Path

import psutil

from .config import MIB
from .errors import limit


def memory():
    parent = psutil.Process()
    rss = parent.memory_info().rss
    for child in parent.children(recursive=True):
        try:
            rss += child.memory_info().rss
        except psutil.NoSuchProcess:
            pass
    available = psutil.virtual_memory().available
    current = 0
    try:
        current = int(Path("/sys/fs/cgroup/memory.current").read_text())
        ceiling = int(Path("/sys/fs/cgroup/memory.max").read_text())
        available = min(available, ceiling - current)
    except (OSError, ValueError):
        pass
    limit(available > 100 * MIB and rss < 550 * MIB)
    return rss, current
