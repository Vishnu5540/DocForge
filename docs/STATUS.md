# DocForge · Phase 0 and Phase 1

**Draft checkpoint. Release blocked.** [PR #1](https://github.com/Vishnu5540/DocForge/pull/1) on codex/docforge-p0-p1. [Tested source efd81ba](https://github.com/Vishnu5540/DocForge/commit/efd81ba360c716ed8b10979ab9eb2f78ac8a2f9f). The subsequent evidence commit changes documentation only.

## Implemented

Python 3.12 platform locks, admission controls, isolated worker, scoped temporary storage, validation, bounded previews, synthetic inputs and Streamlit pages for Combine, Clean and Compare. Original data stays unchanged. Tests reopen exports and check values, schema, row provenance, audit counts, injection handling and comparison formatting. No later tools, offline installer, public license or deployment.

## Verification

[Workflow 51932970169](https://github.com/Vishnu5540/DocForge/actions/runs/51932970169) used fresh standard hosted runners. Full regression includes resource tests. The separate resource command repeats a subset. [Test boundaries](TEST_MATRIX.md) and [capacity measurements](PERFORMANCE.md).

OS | Full regression | Core and engines | Resource rerun | Startup
---|---|---|---|---
[Ubuntu 26.04](https://github.com/Vishnu5540/DocForge/actions/runs/51932970169/job/160565968497) | 30 passed in 11.50 s | 92% | 6 passed in 7.18 s | Health and Chrome home smoke at requested widths 1280 and 390
[Windows 2025](https://github.com/Vishnu5540/DocForge/actions/runs/51932970169/job/160565967919) | 30 passed in 18.66 s | 92% | 6 passed in 9.72 s | Health passed

Both passed pip check after runtime and development installs, imports, Ruff lint and formatting, package metadata screening and Streamlit AppTest. No skipped regression tests. Runtime and development audits both failed on both platforms.

```sh
python -m pip check
python -m ruff check .
python -m ruff format --check --diff .
python -m pytest -q -s --cov=docforge.core --cov=docforge.engines --cov-report=term-missing --cov-fail-under=85
python -m pytest -m resource -q -s
python scripts/smoke_cloud.py
python scripts/check_licenses.py
python -m pip_audit -r requirements.txt
python -m pip_audit -r requirements-dev.txt
```

## Remaining gates

1. Pillow 13.0.0 is a Streamlit dependency. [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) concerns ImageMath arithmetic. No patched version listed at review. The spreadsheet engines do not call ImageMath. Keep audits blocking. Resolve a patched stable wheel on both platforms when available and rerun the entire matrix.
2. [Wheel metadata](../THIRD_PARTY_LICENSES.md) is preliminary. Complete native and frontend notice review and collect required texts before distribution. Confirm original licensing with the owner. Locks are exact, without hashes.
3. Validate actual hosting capacity and multi-client behavior after authorization. CI samples do not establish worst-case memory safety. See [deployment checklist](DEPLOYMENT.md). No deployment performed.

## Earlier runs

[Resolution](https://github.com/Vishnu5540/DocForge/actions/runs/51931217048) used pip freeze on each platform after binary installs. Both runtime lists matched. Windows tooling added colorama. [Initial UI run](https://github.com/Vishnu5540/DocForge/actions/runs/51932163679) identified an AppTest path issue. [Subsequent regression](https://github.com/Vishnu5540/DocForge/actions/runs/51932577981) confirmed the fix. [Expanded profiling](https://github.com/Vishnu5540/DocForge/actions/runs/51932756659) exposed a lint finding in the license script, fixed in the tested revision.
