# Phase 1 in progress

Branch codex/docforge-p0-p1. No release. Python 3.12 installation and pip check passed on Ubuntu and Windows. Locks from pip freeze on each platform (8eb6aa9), no hashes.

[Engine checks at b8533ff](https://github.com/Vishnu5540/DocForge/actions/runs/51931949789) passed 18 tests per platform with 91% coverage. Ubuntu 55 files took 0.294 s with peak 129331200 bytes. Windows took 0.485 s with peak 107819008 bytes. CI failed lint and Pillow CVE-2026-137940 on both locks.

[UI checks at 9477bf5](https://github.com/Vishnu5540/DocForge/actions/runs/51932163679) exposed a relative AppTest path failure on Ubuntu. Startup health passed. Rerun after path and lint fixes. Verify license texts and wait for a patched Pillow before release.

[0f2bb9f](https://github.com/Vishnu5540/DocForge/actions/runs/51932577981) passed 27 tests on both platforms, including three uploaded workflows with reset. Ubuntu ChromeDriver rendered home at desktop and narrow window settings. Both audits remained blocked.

[3f5d0d2](https://github.com/Vishnu5540/DocForge/actions/runs/51932756659) passed Ubuntu's 28 tests, 92% coverage and six resource reruns. Correcting Ruff's re.IGNORECASE finding and expanding XML and session checks. No deployment.
