"""Read license texts only from integrity-checked public frontend archives."""

import base64
import hashlib
import io
import json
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
    directory = repo.get("directory", "") if isinstance(repo, dict) else ""
    if directory and not re.fullmatch(r"[\w.@/-]+", directory):
        directory = ""
    if ".." in directory.split("/") or directory.startswith("/"):
        directory = ""
    names = (
        "LICENSE",
        "LICENSE.md",
        "LICENSE.txt",
        "license",
        "LICENCE",
        "LICENSE-MIT",
        "MIT-LICENSE",
        "COPYING",
        "COPYRIGHT",
        "LICENSE-MIT.txt",
    )
    paths = [f"{directory}/{name}" for name in names] if directory else []
    paths.extend(names)
    for filename in paths:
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
    dest.mkdir(parents=True, exist_ok=True)
    (dest / (spec.replace("/", "__") + ".txt")).write_bytes(body)


def notices(session, data, spec):
    dist = data["dist"]
    url = dist["tarball"]
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc != "registry.npmjs.org":
        return "UNVERIFIED"
    method, _, encoded = dist.get("integrity", "").partition("-")
    if method != "sha512":
        return source_license(session, data, spec)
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
    readmes = []
    candidates = Path("notices/streamlit/task003-candidates.txt")
    investigate = spec in candidates.read_text().splitlines()
    credits = set()
    with tarfile.open(fileobj=archive, mode="r|gz") as bundle:
        for index, item in enumerate(bundle):
            total += item.size
            if total > MAX_EXPANDED or index > 30000:
                return "OVERSIZE"
            if not item.isfile():
                continue
            basename = item.name.rsplit("/", 1)[-1]
            root_file = item.name.count("/") == 1
            # Only package-root notice files are accepted automatically; nested
            # licenses and README grants need manual attribution verification.
            is_notice = re.fullmatch(
                r"(?:licen[cs]e|notice|copying|copyright|mit[-_.]licen[cs]e)(?:[. _-][\w ._-]+)?",
                basename,
                re.IGNORECASE,
            )
            is_readme = root_file and re.fullmatch(
                r"readme(?:\.[\w.-]+)?", basename, re.IGNORECASE
            )
            sampled = None
            if investigate and item.size < 300000 and len(credits) < 20:
                with bundle.extractfile(item) as source:
                    sampled = source.read()
                    lines = sampled.decode(errors="ignore").splitlines()
                    for line in lines:
                        if len(line) <= 250 and re.search(
                            r"copyright|©|^\s*(?:\*|//)?\s*\(c\)|@author",
                            line,
                            re.IGNORECASE,
                        ):
                            credits.add(line.strip())
            if not is_notice and not is_readme:
                continue
            if item.size > 512000 or len(texts) + len(readmes) > 25:
                continue
            body = sampled
            if body is None:
                with bundle.extractfile(item) as stream:
                    body = stream.read()
            if is_notice and root_file:
                texts.append(item.name.encode() + b"\n\n" + body)
            elif is_notice or (
                b"permission is hereby granted" in body.lower()
                and b"copyright" in body.lower()
            ):
                readmes.append(item.name.encode() + b"\n\n" + body)
    if investigate:
        record = [
            spec,
            data["author"].get("name")
            if isinstance(data.get("author"), dict)
            else None,
            data.get("repository"),
            data.get("gitHead"),
            [re.sub(r"<[^>]*@[^>]*>", "", line) for line in sorted(credits)[:20]],
            dist["integrity"],
        ]
        print("PROVENANCE", json.dumps(record))
    if not texts:
        upstream = source_license(session, data, spec)
        if upstream == "UPSTREAM":
            return upstream
        if readmes:
            save(spec, b"\n\n".join(readmes))
            return "REVIEW_EMBEDDED"
        return upstream
    save(spec, b"\n\n".join(texts))
    return "COLLECTED"
