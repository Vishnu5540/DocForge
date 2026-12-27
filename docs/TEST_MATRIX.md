# Verification scope

The push workflow uses read-only repository permissions, Python 3.12 and standard hosted Windows and Ubuntu runners. It installs binary wheels, checks dependencies and imports, adds the development lock under platform constraints and checks again. No uploaded customer files are used.

| Suite | Evidence checked |
| --- | --- |
| tests/test_tools.py | Mixed inputs, sheet/header choice, UTF-8 BOM, header normalization, strict and union output, manual mapping, atomic vs partial errors, literal dangerous text and escaped CSV, deduplication, audit sizes, decimal and date rules, composite reconciliation, missing and duplicate keys, changed values and styles |
| tests/test_tools.py resource tests | Busy lock, timeout, invalid input count, repeated runs and session invalidation, regenerated 55-file and 100,000-row exports opened by openpyxl |
| tests/test_limits.py | Expiry, path escape, output and memory guards, compression ratio, malformed records, inspection rejection, preview and independent business job counts |
| tests/test_app.py | Home navigation, upload, inspect, preview where applicable, process, artifact presence and reset through Streamlit AppTest |
| scripts/smoke_cloud.py | Loopback server health on both runners, ChromeDriver home content at two requested window widths on Ubuntu |
| scripts/check_licenses.py | Installed package declarations against the lock. This cannot establish the complete licensing of vendored source or native libraries. |

## Release hardening 002

[Full matrix](https://github.com/Vishnu5540/DocForge/actions/runs/51979679230) · 5371d3f07d6be9ced60fdf1b937d94b33be4407b. Both jobs install the existing exact Python 3.12 wheel locks. Run results are recorded in [STATUS](STATUS.md).

| Added coverage | Expected behavior |
| --- | --- |
| XLSX coordinates | Duplicate or out-of-order cells, incorrect row, zero row, range in a cell address and excessive column all reject |
| Atomicity and partial mode | Reject ragged rows by default and all-invalid batches even with consent. Under explicit partial mode, show a warning, mark both filenames, reconcile one accepted multiline record and identify the skipped file in Issues |
| Safe output | Prefix invisible-character formula candidates in CSV and keep cleaned and modified cells literal in XLSX |
| Reconciliation | Duplicate normalized composite keys on either side block preview and export without classification totals. Preserve tiny fixed-point decimals and handle nonfinite or excessive numeric text |
| tests/test_worker_boundaries.py | Two overlapping requests, cancellation of discarded timers, retry registration on locked directories, actual child timeout, simulated RSS abort and abnormal exit, lock release, no leaked child PID or exception text |
| License and advisory gates | Inspect platform inventories, stable wheel availability, Streamlit dependency metadata and registry declarations. Compare the frontend snapshot with the package source notices. Run both pip audits without exclusions. Report distribution holds separately |

## Evidence boundaries

Tests check representative synthetic files. They do not attest to fidelity on all Excel producers. The browser smoke tests check text, not screenshots, keyboard navigation, downloads or exact CSS viewport widths. Concurrency is exercised with two threads and separate session states, including one request held in input staging. Actual concurrent browsers, adversarial scheduling and crash recovery still require hosted testing. The suite does not reproduce host OOM, sustained load, real cgroup throttling, a 2-million-cell worst case or an offline installation.

Use the exact commands in the [workflow](../.github/workflows/resolve.yml) in cloud CI. A passing regression step does not override a failing audit.
