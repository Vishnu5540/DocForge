# Release readiness · Task 003

**Hold release.** [Draft PR #1](https://github.com/Vishnu5540/DocForge/pull/1); [review and actual evidence](RELEASE_REVIEW_003.md); [CI](https://github.com/Vishnu5540/DocForge/actions/runs/51981460952). Both platforms passed 46 tests, 93% rounded coverage and 12 resource tests. Initial lint failed on a regex alias; corrected in the follow-up [CI run 51982072016](https://github.com/Vishnu5540/DocForge/actions/runs/51982072016), which passed lint, format and all application checks on both platforms. Pillow remains unpatched at 13.0.0, both audits and distribution gates remain blocking. Frontend notice gap reduced from 58 to 52 (six collected, eleven embedded/manual review, 41 missing). No dependency changes, merge, deployment, spending or Phase 2. Hosted scope and Windows redistribution scope are distinguished, neither cleared.

---

# Release hardening 002 · Draft PR #1

**Hold release.** [PR #1](https://github.com/Vishnu5540/DocForge/pull/1) on codex/docforge-p0-p1 remains unmerged and undeployed. [Tested implementation 5371d3f07d6be9ced60fdf1b937d94b33be4407b](https://github.com/Vishnu5540/DocForge/commit/5371d3f07d6be9ced60fdf1b937d94b33be4407b) follows the previous evidence commit 4e9ab93. A documentation-only commit records the results. No Phase 2 work or runtime dependency changes.

## Results

[Python 3.12 matrix](https://github.com/Vishnu5540/DocForge/actions/runs/51979679230) · [test scope](TEST_MATRIX.md) · [benchmarks](PERFORMANCE.md) · [third-party review](../THIRD_PARTY_LICENSES.md).

Runner | Full pytest | Core and engines | Resource subset | Smoke
---|---|---|---|---
[Ubuntu 26.04](https://github.com/Vishnu5540/DocForge/actions/runs/51979679230/job/160713011205) | 46 passed in 14.36 s | 93% | 12 passed in 8.04 s | Health, Chrome at requested widths 1280 and 390
[Windows 2025](https://github.com/Vishnu5540/DocForge/actions/runs/51979679230/job/160713010895) | 46 passed in 21.46 s | 93% | 12 passed in 10.82 s | Health

No unexpected skips. The resource rerun repeats tests in the full suite. The locked installs, pip checks, import checks, Ruff, regression, resource subset, Streamlit health, package inventory and applicable frontend checks passed. The overall workflow is red. Each platform failed the runtime audit, development audit and distribution check.

## Changes verified

* Reject invalid and conflicting XLSX cell references before openpyxl can overwrite or relocate data. Fail closed on I/O failures. Invalid source records can be omitted only by explicit Combine consent.
* Mark partial exports in both filenames, the UI and workbook summary. Harden CSV escaping for invisible prefixes. Preserve exact fixed-point text on small decimal conversions. Keep nonfinite text out of tolerance arithmetic. Suppress reconciliation totals when duplicate keys make matching ambiguous.
* Apply deadlines while staging, before launch and on exit. Reject nonzero worker exits. Reap aborted workers and check available memory and disk again at completion. Cancel reset timers. Retain the storage reservation and schedule another cleanup attempt if a file is still locked. Timer cleanup assumes a live process.

## Release gates and next actions

1. **Security blocked.** Both installed Streamlit 1.69.0 wheels declare `pillow<14,>=9.2.0` unconditionally. Altair's additional edge is for its documentation extra. Removing Pillow breaks the required Streamlit dependency graph. Both runners queried stable compatible wheels with `python -m pip index versions Pillow --only-binary=:all:`. Latest and installed were 13.0.0. The [reviewed advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) lists all versions through 13.0.0 as affected with no patched version at review. The issue affects ImageMath integer division and modulo. The MVP does not invoke those operations. No exemption, downgrade or patch was applied. Recheck the advisory and PyPI before changing pins. Once a verified stable fix is available, resolve on both platforms and repeat the complete workflow.
2. **Distribution blocked.** Review GCC runtime exception terms against the project's no-GPL rule, Windows runtime redistribution, certifi and 58 frontend attribution gaps in the linked inventory. Require supportable license terms and a complete notice set for the delivered assets. CI records possible dependency matches conservatively.
3. **Hosting unverified.** [Deployment instructions](DEPLOYMENT.md) remain conditional on owner authorization. Validate real multi-browser contention, capacity, retention and cancellation on an approved host. No public deployment, licensing decision or launch was made.

## Prior checkpoint · historical only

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

