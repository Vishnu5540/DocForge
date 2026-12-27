import json
import sys
import tempfile
import uuid
from dataclasses import asdict
from pathlib import Path

from .contracts import Clean, Combine, Compare, InputFile, JobResult, Source
from .errors import ValidationError


def main(root):
    tempfile.tempdir = str(root)
    try:
        from docforge.engines.tabular.reader import execute

        files, sources, tool, options, mode = json.loads((root / "request").read_text())
        inputs = [InputFile(**(f | {"path": Path(f["path"])})) for f in files]
        result = execute(
            inputs,
            [Source(**s) for s in sources],
            {"Combine": Combine, "Clean": Clean, "Compare": Compare}[tool](**options),
            mode,
        )
    except ValidationError as exc:
        result = JobResult("rejected", warnings=[exc.code + " · " + str(exc)])
    except Exception:  # noqa: BLE001 - sanitize unexpected faults at the process boundary
        result = JobResult(
            "failed", warnings=["Check your export. Reference " + uuid.uuid4().hex[:10]]
        )
    payload = json.dumps(asdict(result), default=str)
    if len(payload) > 2000000:
        payload = json.dumps(
            asdict(
                JobResult("rejected", warnings=["Reduce preview size or file count."])
            )
        )
    (root / "response").write_text(payload)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
