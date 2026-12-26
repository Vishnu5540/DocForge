"""Read license texts only from integrity-checked public frontend archives."""

import base64
import hashlib
import io
import re
import tarfile
from pathlib import Path
from urllib.parse import urlsplit

MAX_ARCHIVE = 40 * 1024 * 1024
MAX_EXPANDED = 200 * 1024 * 1024


def notices(session, data, spec):
    dist = data["dist"]
    url = dist["tarball"]
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc != "registry.npmjs.org":
        return "UNVERIFIED"
    method, _, encoded = dist.get("integrity", "").partition("-")
    if method != "sha512":
        return "UNVERIFIED"
    archive = io.BytesIO()
    with session.get(url, stream=True, timeout=15, allow_redirects=False) as res:
        res.raise_for_status()
        for chunk in res.iter_content(65536):
            if archive.tell() + len(chunk) > MAX_ARCHIVE:
                return "OVERSIZE"
            archive.write(chunk)
    expected = base64.b64decode(encoded, validate=True)
    if hashlib.sha512(archive.getbuffer()).digest() != expected:
        return "UNVERIFIED"
    archive.seek(0)
    total = 0
    texts = []
    with tarfile.open(fileobj=archive, mode="r|gz") as bundle:
        for index, item in enumerate(bundle):
            total += item.size
            if total > MAX_EXPANDED or index > 30000:
                return "OVERSIZE"
            if not item.isfile() or not re.fullmatch(
                r"package/(?:licen[cs]e|notice|copying|copyright)(?:[.-][\w.-]+)?",
                item.name,
                re.IGNORECASE,
            ):
                continue
            if item.size > 512000 or len(texts) > 12:
                return "OVERSIZE"
            with bundle.extractfile(item) as stream:
                texts.append(item.name.encode() + b"\n\n" + stream.read())
    if not texts:
        return "MISSING"
    dest = Path("wheel-review/frontend-texts")
    dest.mkdir(exist_ok=True)
    (dest / (spec.replace("/", "__") + ".txt")).write_bytes(b"\n\n".join(texts))
    return "COLLECTED"
