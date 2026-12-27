import re
import unicodedata

from .errors import UnsupportedDocumentError


def safe(name, index):
    leaf = unicodedata.normalize("NFKC", name).replace("\\", "/").split("/")[-1]
    base, _, ext = leaf.rpartition(".")
    ext = ext.lower()
    if ext not in ("csv", "xlsx"):
        raise UnsupportedDocumentError("Export a macro-free XLSX or CSV.")
    return f"{index + 1:03d}_" + re.sub(r"[^\w -]", "_", base)[:90] + "." + ext
