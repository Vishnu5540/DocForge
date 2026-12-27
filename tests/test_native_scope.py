from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from scripts.verify_numpy import digest, verify_wheel


def test_wheel_content_and_native_scope(tmp_path):
    path = tmp_path / "upstream.whl"
    native = tmp_path / "numpy" / "module.so"
    native.parent.mkdir()
    native.write_bytes(b"synthetic")
    with ZipFile(path, "w") as archive:
        archive.writestr("numpy/module.so", native.read_bytes())
    installed = SimpleNamespace(
        files=["numpy/module.so"], locate_file=tmp_path.joinpath
    )
    expected = digest(path.read_bytes())
    files, names = verify_wheel(path, expected, installed)
    assert names == {"numpy/module.so"}
    assert files["numpy/module.so"] == digest(b"synthetic")
    with pytest.raises(ValueError, match="digest mismatch"):
        verify_wheel(path, "incorrect", installed)
    installed.files.append("numpy/extra.so")
    with pytest.raises(ValueError, match="native inventory"):
        verify_wheel(path, expected, installed)
    native.write_bytes(b"modified")
    with pytest.raises(ValueError, match="differs"):
        verify_wheel(path, expected, installed)
