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


def source_license(session, data, spec):
    """Only inspect a repository pinned to a published commit, never a moving branch."""
    repo = data.get("repository", {})
    url = repo.get("url", "") if isinstance(repo, dict) else str(repo)
    match = re.search(r"github\.com[/:]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", url)
    ref = data.get("gitHead", "")
    if not match or not re.fullmatch("[a-f0-9]{40}", ref or ""):
        return "MISSING"
    base = f"https://raw.githubusercontent.com/{match[1]}/{ref}"
    for filename in ("LICENSE", "LICENSE.md", "LICENSE.txt", "license"):
        link = f"{base}/{filename}"
        with session.get(link, stream=True, timeout=8, allow_redirects=False) as res:
            if res.status_code != 200:
                continue
            body = res.raw.read(512001, decode_content=True)
            if not 50 <= len(body) <= 512000 or b"\0" in body:
                continue
            save(spec, link.encode() + b"\n\n" + body)
            return "UPSTREAM"
    return "MISSING"


def save(spec, body):
    dest = Path("wheel-review/frontend-texts")
    dest.mkdir(exist_ok=True)
    (dest / (spec.replace("/", "__") + ".txt")).write_bytes(body)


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
                r"[\w@.-]+/(?:licen[cs]e|notice|copying|copyright)(?:[.-][\w.-]+)?",
                item.name,
                re.IGNORECASE,
            ):
                continue
            if item.size > 512000 or len(texts) > 12:
                return "OVERSIZE"
            with bundle.extractfile(item) as stream:
                texts.append(item.name.encode() + b"\n\n" + stream.read())
    if not texts:
        return source_license(session, data, spec)
    save(spec, b"\n\n".join(texts))
    return "COLLECTED"
