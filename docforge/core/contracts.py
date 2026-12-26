from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class InputFile:
    id: int
    name: str
    path: Path
    size: int
    kind: str


@dataclass(frozen=True)
class Source:
    sheet: str = ""
    header: int = 1
    delimiter: str = ","
    encoding: str = "utf-8-sig"
    mapping: tuple[str, ...] = ()


@dataclass(frozen=True)
class Combine:
    union: bool = False
    partial: bool = False
    csv: bool = False


@dataclass(frozen=True)
class Clean:
    columns: tuple[str, ...] = ()
    trim: bool = False
    collapse: bool = False
    case: str = ""
    blanks: bool = False
    keys: tuple[str, ...] = ()
    last: bool = False
    date: str = ""
    decimal: str = ""


@dataclass(frozen=True)
class Compare:
    keys: tuple[str, ...] = ()
    trim: bool = False
    fold: bool = False
    normalize_keys: bool = False
    tolerance: str = ""
    date: str = ""
    unchanged: bool = False


@dataclass(frozen=True)
class Artifact:
    path: Path
    size: int
    mime: str


@dataclass
class JobResult:
    status: str = "success"
    artifacts: list[Artifact] = field(default_factory=list)
    counts: dict = field(default_factory=dict)
    warnings: list = field(default_factory=list)
    preview: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
