# Phase 1 in progress

Branch codex/docforge-p0-p1. No release. Python 3.12 installation and pip check passed on Ubuntu and Windows. Locks from pip freeze on each platform (8eb6aa9), no hashes.

[Engine checks at b8533ff](https://github.com/Vishnu5540/DocForge/actions/runs/51931949789) passed 18 tests per platform with 91% coverage. Ubuntu 55 files took 0.294 s with peak 129331200 bytes. Windows took 0.485 s with peak 107819008 bytes. CI failed lint and Pillow CVE-2026-137940 on both locks.

[UI checks at 9477bf5](https://github.com/Vishnu5540/DocForge/actions/runs/51932163679) exposed a relative AppTest path failure on Ubuntu. Startup health passed. Rerun after path and lint fixes. Verify license texts and wait for a patched Pillow before release.
