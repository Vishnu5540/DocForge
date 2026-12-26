# AGENTS.md — DocForge
Revision 1.0 | 2026-12-26 | Applies to entire repository.

## 1. Mission, scope and release gates

Build an original, high-quality 10-in-1 Streamlit document/spreadsheet suite for
global office workers and freelancers. Product promise: less manual office work
with no signup, ads, watermarks, mandatory payments, or cryptic errors. Free web
tools build trust and leads for future custom B2B automation.

**Read DOCFORGE_BLUEPRINT.md for detailed acceptance, threat model, resource
policies, workflow specifications, test matrix, deployment and distribution.
Read docs/STATUS.md if it exists. Both documents govern implementation; do not
ignore detailed requirements.** This file is the concise repo instruction set.

Locked decisions:
- One public GitHub core, Python 3.12, Streamlit Community Cloud, no DB or paid
  API/hosting/domain/service, English UI and international date/currency data.
- Develop and test solely in remote Codex cloud/GitHub Actions. Do not ask the
  owner to install an IDE, Python or run local development commands.
- Recommend Apache-2.0 for original public core, separate future private modules.
  Owner to confirm exact license before publication; no AGPL/GPL dependencies.
- Free Windows run.bat for local privacy after setup, separate optional paid
  self-contained bundle later (not in V1). Cloud processing is remote; never
  claim uploads stay on-device or guarantee deletion/privacy/compliance.
- No OCR in V1: detect likely scanned pages, warn, allow selected digital pages.
  No Word conversion, standalone PDF-to-images, permanent redaction, macros,
  legacy Excel formats or AI extraction. Do not clone existing products' UI.
- No account, database, telemetry SDK, uploaded-content logging, secrets, external
  upload, forced contact capture or persistent document storage.

| Phase | In-scope release deliverables |
| --- | --- |
| P0 | Foundation, dependency resolution, UI, validation, safety/job framework, synthetic data, CI |
| P1 | Three MVP Excel hero tools: Combine, Clean, Compare/Reconcile |
| P2 | Four PDF tools: Merge, Split/Extract, Protect/Unlock, Compress |
| P3 | Three tools: PDF Tables to Excel, Batch Invoices, Business Dashboard |
| P4 | Full release QA/docs, offline compatibility, measured cloud tests, release |

First task: build P0 then P1, stop at tested MVP checkpoint for owner approval.
P2/P3/P4 require subsequent authorization. Never show active unimplemented
tools or claim all ten shipped early. Within authorized scope work autonomously:
inspect git status, preserve owner edits, implement, test, repair, review, update
docs/STATUS.md with phase, commit, tests/results, measurements, blockers and next
action. Use branch/PR, coherent commits, no force push; no public publishing,
merging, spending, new external accounts, permission changes or destructive
actions without approval. Ask only about decisions outside scope or blockers.
If install/network/CI access fails, record exact failure and cloud workaround;
do not fake a result. Release evidence requires real test outputs and commit.

## 2. Directory structure

Create in stages; never create empty fake tools/pages.

```text
docforge/
  AGENTS.md
  DOCFORGE_BLUEPRINT.md
  README.md
  LICENSE (after owner approval)
  THIRD_PARTY_LICENSES.md
  SECURITY.md
  PRIVACY.md
  CHANGELOG.md
  pyproject.toml
  requirements.in
  requirements.txt
  requirements-windows.txt
  requirements-dev.in
  requirements-dev.txt
  .gitignore
  .streamlit/config.toml
  app.py
  docforge/
    __init__.py
    core/
      __init__.py
      config.py
      contracts.py
      errors.py
      validate.py
      names.py
      resources.py
      jobs.py
      worker.py
      session.py
      storage.py
    engines/
      __init__.py
      tabular/
        __init__.py
        reader.py
        schema.py
        writer.py
        combine.py
        clean.py
        compare.py
        dashboard.py
      pdf/
        __init__.py
        common.py
        render.py
        merge.py
        split.py
        protect.py
        compress.py
        tables.py
      invoices.py
    ui/
      __init__.py
      home.py
      registry.py
      components.py
      styles.py
      pages/
        __init__.py
        combine.py
        clean.py
        compare.py
        merge.py
        split.py
        protect.py
        compress.py
        tables.py
        invoices.py
        dashboard.py
        privacy.py
  assets/logo.svg
  assets/fonts/
  sample_data/README.md
  sample_data/generated/
  scripts/
    generate_fixtures.py
    profile_jobs.py
    smoke_cloud.py
    check_licenses.py
    setup_offline.bat
  run.bat
  tests/
    conftest.py
    fixtures/
    unit/
      test_validate.py
      test_names.py
      test_resources.py
      test_storage.py
      test_schema.py
      test_reader.py
      test_writer.py
      test_combine.py
      test_clean.py
      test_compare.py
      test_pdf_common.py
      test_pdf_merge.py
      test_pdf_split.py
      test_pdf_protect.py
      test_pdf_compress.py
      test_pdf_tables.py
      test_invoices.py
      test_dashboard.py
    integration/
      test_jobs.py
      test_session_isolation.py
      test_exports.py
      test_hostile_inputs.py
      test_app.py
      test_offline.py
      test_resource_limits.py
  docs/
    STATUS.md
    PRODUCT.md
    DEPLOYMENT.md
    OFFLINE.md
    UX_ACCEPTANCE.md
    SECURITY_MODEL.md
    PERFORMANCE.md
    TEST_MATRIX.md
    RELEASE_CHECKLIST.md
    DISTRIBUTION.md
  .github/
    workflows/ci.yml
    workflows/offline-smoke.yml
    dependabot.yml
```

app.py is navigation/bootstrap only. registry maps only available tool IDs to
labels, descriptions and page functions; engines independent of Streamlit.
Shared upload, preview, controls, results, reset and error UI in components.py.

## 3. Runtime and dependency lock

Use Python 3.12 (pyproject requires >=3.12,<3.13).
Bootstrap direct pinned inputs for P0/P1 (requirements.in):

```requirements
streamlit==1.69.0
pandas==3.1.2
openpyxl==3.1.5
XlsxWriter==3.3.7
psutil==7.2.2
defusedxml==0.7.1
```

P2/P3 additions (union with the first block for full V1):

```requirements
pypdf[crypto]==7.4.2
pikepdf==10.19.0
pypdfium2==5.14.0
Pillow==12.3.0
pdfplumber==0.11.10
reportlab==5.2.0
```

requirements-dev.in:

```requirements
pytest==9.2.0
pytest-cov==7.1.0
ruff==0.17.8
pip-audit==2.10.1
pip-tools==7.7.0
```

These exact direct versions are candidate pins based on published package
versions, not an installed/tested co-resolution or security guarantee.
Start requirements.txt with P1 direct pins only if needed for bootstrap, then
resolve all transitive dependencies with pip-tools or equivalent. Commit
requirements.txt as exact tested Linux deployment lock; requirements-windows.txt
as tested Windows lock, requirements-dev.txt resolved with matching runtime
constraints (platform markers if necessary). Prefer package hashes where they
work with platform installation; record actual resolver method and checks.
Install clean Python 3.12 environments, pip check, imports, vulnerability audit
and license review. Prefer binary wheels for Linux/Windows. If a pin is
incompatible, has known relevant vulnerabilities, or wheels unavailable, choose
compatible fixed stable pin, record reason, regenerate lock and verify CI; block
release when unresolved. No arbitrary indexes, unreviewed scripts or paid APIs.
If task's network restricted, use approved cloud environment setup or GitHub
CI; no pretending dependency checks passed. Add dependencies only as needed.

Libraries: Streamlit Apache-2.0; pandas/openpyxl/XlsxWriter/psutil/defusedxml
permissive; pypdf BSD-3-Clause; pikepdf MPL-2.0 (unmodified file-level-copyleft
library, follow notices/source duties); pypdfium2 Apache-2.0/BSD-3-Clause plus
bundled notices; pdfplumber MIT, Pillow HPND, ReportLab BSD-style. Audit actual
versions including native wheels, fonts/icons and all transitive dependencies;
create THIRD_PARTY_LICENSES.md and required texts. No PyMuPDF/fitz, Ghostscript,
Tesseract, LibreOffice, AGPL/GPL, external CDNs, OCR or proprietary APIs.
Prefer built-in Streamlit charts + XlsxWriter charts; don't add Plotly gratuitously.
No legal/compliance guarantee; check platform terms and licensing at release.

## 4. Contracts and error handling

InputFile: stable job-local ID, safe display name, measured size/type, seekable
binary input or job-local path. Typed options per engine; validate/inspect/process
interface; inspect returns bounded metadata/preview; JobResult with status
(success/partial/rejected/failed), artifacts, counts, warnings, measurements.
Artifact has sanitized filename, MIME, actual size and private job-local file
handle/path; verify path, size and generated format before download.
Processing engines importable without Streamlit, don't mutate source.
Explicit exceptions ValidationError, ResourceLimitError, UnsupportedDocumentError,
WrongPasswordError, ProcessingTimeoutError, BusyError, safe stable code and next
action. Catch targeted parser faults; never expose stack trace/paths/content in
errors/logs. Unknown failures get generic message and safe diagnostic ID.
Reopen XLSX/PDF/ZIP and validate expected results when feasible. Partial output
only opt-in with exact warnings/skip counts; atomic otherwise.

## 5. Limits and memory-safe architecture

Official Community Cloud approximate February 2024 limits are variable: RAM
690 MB-2.7 GB, CPU 0.078-2 cores, storage up to 50 GB; no SLA. Hibernation possible.
Initial conservative cloud caps, all adjustable down after profiling:

| Resource | Start cap |
| --- | --- |
| PDF/CSV per file | 25 MiB |
| XLSX per file | 10 MiB |
| Aggregate input | 50 MiB, 100 files |
| Tabular | 100k data rows total, 200 cols, 2M materialized cells |
| Sheets | 20 inspected per workbook |
| ZIP/XML expanded | 150 MiB per XLSX, 250 MiB total, 10k entries/file |
| PDF | 500 total pages merge/split, 100 compress, 50 extract tables |
| Thumbnail | max 1.5M pixels, render one at time, show <=4 |
| Preview | <=100 rows x 30 cols or one page |
| Invoices | <=100 PDFs, 1k total items, <=100/invoice, 2 MiB logo |
| Output | <=35 MiB total; one result/session |
| Work | 1 global heavy worker, no unbounded queue; 30s inspect/120s process deadline |
| Worker resource | provisional combined parent+child RSS soft 450 MiB, hard 550 MiB |
| Temp | <=250 MiB/job, artifacts TTL <=15 min |

Reserve ~100 MiB below observed effective cgroup/host limit, measure actual
baseline and parent+child RSS/cgroup consumption, reduce caps when necessary.
Cgroup memory limits and shared RSS accounting vary. Don't guarantee OOM
prevention: upload can allocate before aggregate validation, host OOM can kill
app, shared hosting can throttle. Under unsafe batches reject with suggestions;
test 55+ small files before advertising 50+. Offline limits default same until
measured, hardware-dependent and bounded.

Required coding patterns:
1. Lazy import heavy dependencies per engine. No document parsing on home load
   or every Streamlit rerun; explicit inspect/process and bounded previews.
2. Use seekable stream, rewind, small io.BytesIO; spooled temp or real temp files
   for larger artifacts. Avoid repeated getvalue(), bytes(), base64 of PDFs, full
   DataFrame process serialization, retaining rendered bitmaps, concat loops.
   Stream CSV chunks/rows and openpyxl read_only/write_only; close handles;
   check actual row/column counts, not just declared dimensions. Use bounded
   pandas and XlsxWriter constant_memory where compatible; reuse finite styles.
3. Isolated per-job temporary dirs with random IDs and scoped cleanup; one
   active job/user and one process-wide slot for heavy inspect/processing.
   Shared control state holds no private documents/passwords; nonblocking busy
   response. Check aggregate active artifact/input budget. Never cache uploads,
   passwords, outputs, previews, DataFrames with st.cache_data/st.cache_resource.
4. Spawn cross-platform worker process or explicit subprocess arg list (no shell),
   importable guarded worker entry; no Streamlit imports in worker. Pass private
   files/options and bounded IPC, not huge DataFrames; passwords in private IPC,
   not argv/env/log. Parent monitors RSS/cgroup/timeout/child tree; kill/join on
   overrun, release lock and cleanup. Test resource caps; process is isolation
   against parser failures, not a complete sandbox. Do not invoke untrusted code
   or network. No untested RLIMIT_AS against large NumPy mappings.
5. Session state bounded and user-specific; invalidate result on input/options
   change/reset, one result per session, use explicit Process; use non-rerun
   download/fragment if supported. Streamlit retains download bytes; account
   for this. TTL sweep inactive artifacts, skip active job and scope deletion
   only to owned temp dirs. No instant deletion guarantee on tab close/crash.
6. Set .streamlit/config.toml server.maxUploadSize=25, browser.gatherUsageStats=false,
   default XSRF/CORS protections enabled, accessible theme, safe error display.
   Never expose raw tracebacks, debug routes, UUID-to-private-path mappings,
   contents or passwords in logs. No persistent user files.

## 6. Safety and real-world data

Validate type/signature and actual structure, not file extension alone.
Only .xlsx/.csv, no macros, encrypted XLSX, XLS/XLSB or uploaded archives.
Check ZIP entry counts/expansion/ratio, bounded decompression actual bytes,
reject traversal and symlinks/nested archives, hardened XML/defusedxml; no
extractall. Reject corrupted dimensions, suspicious huge fields, encoding/ragged
rows with specific errors. CSV UTF-8/BOM by default with explicit delimiter/
encoding overrides; never silently lossy. Do not execute formulae/external links,
macros, active PDF scripts, remote URL or markup. Reject unsupported active,
interactive/XFA/forms or malformed PDFs, warn modifications invalidate signatures
(require confirmation or reject), handle encryption only with correct password.
Do not claim outputs malware-free. Logos PNG/JPG only, pixel/decode limits and
safe markup escaping.

Preserve identifiers, leading zeroes, Unicode, original numeric precision,
date ambiguity, blank vs null, case unless deliberate opt-in. Excel precision
loss can't be recovered; document simple zero-format reconstruction only.
Use Decimal for currency, explicit rounding. Formula presence detected; default
literal safe formula text/reject with next action; optional cached values clearly
warn stale/missing, no recalc. Export new data workbook, not preservation of
whole original sheets/styles/charts/macros. Use XLSX literal string writes,
strings_to_formulas=False/strings_to_urls=False; test formula injection for
=,+,-,@, controls and whitespace; CSV neutralization documented and counted
without changing typed numeric cells. Sanitize filenames, path traversal,
device names, duplicate ZIP entries, control chars, MIME. Original untouched.
No silent discard; explicit partial consent and issues report. Preview bounded,
errors useful. Use synthetic test data; no real customer records in repo.

## 7. UI / UX and ten tool specifications

Design original premium business interface: neutral surfaces, indigo/navy accent,
clean accessible typography, readable contrast/focus, responsive native
Streamlit components, no heavy custom frontend/CDN. Group Excel & Business /
PDF, no fake ratings or decoration. Each page: upload with limits/privacy and
sample -> inspect/preview options -> explicit process -> summary, warnings,
useful filename/Download and reset. Progress real, no auto rerun expensive job.
No clunky sidebar maze, optional options only when needed. Files drag-drop upload
doesn't mean reordering; prefer accessible move controls before custom component.
In-result customization CTA only after owner supplies real contact details.

**P1 (public MVP)**

1. Combine Excel & CSV — hero. Multi-file sheet/header selection and per-file
overrides; 50+ small files within caps. Inspect schema/row count/encoding first;
exact/normalized smart header mapping with manual correction. Default strict
schema, explicit union with blanks, no silent fuzzy merge, duplicate/ambiguous
columns require mapping. Preserve leading zeros and source filename/sheet/row
traceability (safe conflict-free columns); stream row stacking; opt-in partial
with skipped-file issues. Export Combined, Summary, Issues + optional bounded CSV.
Killer UX: multi-file batch, editable mapping, traceable download.
Output docforge_combined.xlsx.

2. Clean Excel. Choose worksheet/file and columns; selectable trim/whitespace/
case, blank row removal, dedupe key + keep first/last, locale-aware date/number
formats. No default destructive ops; missing dedupe keys not deduped by default,
preserve IDs and unchanged cells. Before/after preview with counts; audit
source row/column, before/after/reason; summarize/sample transparently if audit
over cap. Reapply from unchanged original. Cleaned, Changes, Summary output.
Killer UX: precise rules, previews, audit. docforge_cleaned.xlsx.

3. Compare & Reconcile Excel. Two inputs, sheet/header mapping, selected single
or composite key; preview duplicate/missing keys, block ambiguous many-to-many.
Detect added/removed/modified/unchanged regardless of sorting; exact default,
explicit whitespace/case/numeric tolerance/date rules. Report schema mismatch,
unmatched/invalid, before/after cells and reconciled counts. Output Overview,
Added, Removed, Modified, optional Unchanged, Issues; color plus textual status.
Killer UX: key choice, live comparison counts, usable color-coded audit workbook.
docforge_comparison.xlsx.

**P2 (PDF utilities)**

4. Merge PDF. Multi-file reorder with up/down/move-first/last; page counts,
selected ranges/rotation, bounded thumbnails; known-password handling or clear
rejection. Warn signs/form/metadata caveats. Preserve vectors/text; verify page
order/count. Killer UX: easy reorder, visual preview, order verification.
docforge_merged.pdf.

5. Split/Extract PDF. 1-based inclusive ranges 1-3,5,8-10, precise malformed/
reversed/out-of-bound validation; explicit duplicates/order. Extract one,
per-page, N-page groups or explicit range groups. Bounded thumbnail preview,
expected file/page count and ZIP names with page ranges; reopen results.
Killer UX: range validation, visual page select, batch ZIP. source_pages_001-003.pdf.

6. Protect/Unlock PDF. Authorized documents, known current password only;
no guessing or bypass. AES-256 protect with nonempty password confirmation;
verify encryption/password. Unlock verify decryptability with correct password,
clear wrong-password error. Passwords never persisted/logged; private IPC,
clear references after job; batch only safely bounded. Killer UX: obvious
mode, actionable validation, verified output. source_protected.pdf / unlocked.

7. Compress PDF. Lossless safe pikepdf optimization first; optional image-only
lossy modes only if quality/compatibility fixtures pass; otherwise explicitly
offer only lossless. Never rasterize pages or silently drop metadata/text.
Check page counts, text/vector preservation and bounded visual preview.
Show original/result size and savings; if larger or same, offer original.
Killer UX: honest modes, before/after preview, no larger result.
source_optimized.pdf.

**P3 (advanced tools)**

8. PDF Tables → Excel. pdfplumber ruled vs text modes, selected pages, likely
scanned/mixed/no-text detection and warning (no OCR). Side-by-side bounded PDF
and editable table, manual correction/column headers; separate tables default,
explicit compatible concatenation/repeated header removal. Keep provenance and
issues, never hallucinate missing data. Export tables+Issues/Source.
Killer UX: adjustable extraction, preview/edit, clear limitations. source_tables.xlsx.

9. Batch Branded PDF Invoices. Template with invoice_id/customer/description/
quantity/unit_price/tax_rate/date/currency. Required mapping and diagnostics;
group multiple items per invoice, enforce metadata consistency. Decimal,
explicit tax/rounding, currency ISO, company/address/logo/notes; no tax-compliance
claim. Preview branded sample; pagination, escape markup, vetted fonts test
coverage; unsupported glyphs warn. ZIP individual safe names, summary; output
validation, skip only opt-in. Killer UX: template, branded preview, batch ZIP.
docforge_invoices.zip.

10. Instant Business Dashboard. One CSV/XLSX, map date/amount/category (optional
qty/currency), suggestions with explicit confirmation. Invalid dates/amounts,
mixed currencies and ambiguous locale flagged; no mixing unless grouped or
explicit user conversion. Date/category filters, KPI totals/counts/avg/units,
monthly trend and category ranking. Chart data same filtered data as XlsxWriter
download with summary/trend/category/quality; no deceptive axes.
Killer UX: smart mapping, responsive filters, sharable workbook.
docforge_business_report.xlsx.

## 8. Pytest plan and quality gates

Use deterministic synthetic fixtures and expected cells/pages/labels/Decimal
totals, tests reopen outputs with independent parser where practical. No
network/private data or fake success in core tests. Mark unit/integration/
slow/resource/windows/cloud. Add tests when feature exists, no forever-skips.

| Suite | Required checks |
| --- | --- |
| Core/security | malformed signatures, corrupted files, ZIP bomb/traversal/XML, expanded/cell/page/output caps, formula injection literal cells, unsafe names, Unicode, safe errors, no secrets |
| Jobs | second session busy, no cross-session state, cleanup, timeout child kill/join, lock released, stale result invalidation, TTL, limits, artifact path checks |
| Combine | 55 small files, mixed CSV/XLSX, header/schema mapping, strict/union, duplicate headers, sheet choices, IDs, provenance, count reconciliation, partial/atomic |
| Clean | selected ops, dedupe keep rules, no accidental conversion, null/empty, bad dates/decimals, exact audit and unchanged source |
| Compare | shuffle unchanged, composite keys, duplicate/missing, added/removed/modified, tolerance/schema, color+labels, output counts |
| Merge/split | page count/order/rotation, range edges, reject unsupported, encrypt/signed/corrupt, ZIP names/pages |
| Protect | AES-256, wrong/current password, blank mismatch, successful roundtrip, absence of secrets from logs |
| Compress | already optimal and compressible test docs, unchanged or savings, text/vector and visual/number-of-pages fixture tests |
| Tables | ruled/borderless/merged/continued, scanned and mixed, edits, empty/failed, exact data and issues |
| Invoices | grouping, Decimal/tax/currency, long text/page breaks, logo/script coverage, bad rows, PDFs/ZIP validation |
| Dashboard | exact totals/counts/avg/filter, invalid dates, mixed currency, workbook chart values, empty |
| UI/offline | Streamlit AppTest navigation/safe errors/reset and processing integration; browser smoke for released tools/viewport if available; Windows local launch |
| Capacity | baseline + peak RSS, output/temp size, time; 55 small files, near caps, concurrency, repeated jobs, timeouts, no OOM within tested envelope |

CI: Ubuntu + Windows Python 3.12 clean installs from each lock, lint, tests, audit,
license notes, startup smoke; resource suite measured and real Community Cloud
smoke with synthetic inputs before release. GitHub Actions minimal permissions,
reviewed action SHA pins where practical; no untrusted pull_request_target code.
Public CI logs must never contain private data. Free runners only.

Commands:
- python -m pip check
- python -m ruff check .
- python -m ruff format --check .
- python -m pytest -q
- python -m pytest --cov=docforge.core --cov=docforge.engines --cov-report=term-missing --cov-fail-under=85
- python -m pytest -m resource -q
- python -m pip_audit -r requirements.txt
- python -m streamlit run app.py --server.headless true

Correctness/security tests all pass; coverage >=85% core/engines; no unexplained
skips; prior phase regression; validate outputs; actual UI smoke, resource
and licensing evidence. Target warm small jobs <5s (not guarantee); benchmark
55 small files and near limits. Measure actual runtime/peak memory, record
environment and limitations; avoid brittle timing assertions on shared CI.
If real app deployment cannot be proven mark "CI-tested, deployment unverified";
never claim production-ready without evidence. Document actual known issues.

## 9. Cloud deployment and offline

All development in connected remote Codex workspace/GitHub PRs. Browser-only
owner steps if required: create public repo (or initial private repo pending
license; no publishing without authorization); connect Codex & Streamlit;
configure Python 3.12 setup with approved public PyPI access; create Streamlit app
from approved repo/branch/app.py, choose Python 3.12 in deployment Advanced
settings, use free streamlit.app URL if available. No secrets needed. Confirm
observed URL and test all released tools; hibernation/cold starts/variable
resources explained. No charges; if capacity inadequate, tighten or defer.

Windows setup_offline.bat creates venv/installs Windows lock with explicit
internet requirement, no surprise install; run.bat checks existing Python 3.12
and venv, starts 127.0.0.1 only, no downloads/analytics/CDN/network transfers.
CI Windows smoke should exercise startup and health. Document stop/uninstall,
temp behavior. Self-contained bundle future separate phase, not V1.

## 10. Distribution and handover

MVP hero = "Combine 50+ Excel files" within measured caps. Three 20-second demos
combine/clean/compare using synthetic files and actual elapsed processing, no
fake speed. See detailed blueprint for outreach: targets 25 LinkedIn, 25 Excel
communities, 20 freelancers, 20 alumni/office contacts, 10 GitHub/directories
= 100 genuine users, not forecast. Ask 10 users for feedback, seek 3-5 qualified
inquiries and aim for one paid pilot without guarantees; follow community rules,
no spam. CTA only owner-approved real contact link; no invented account/payment.
Donations/paid bundle later; free downloads always available.

Reference official Streamlit app resource/deploy/uploader/download docs; verify
current package PyPI/license metadata before locking; see blueprint exact links.
At every gate return phase, branch+commit, actual commands/counts/CI status,
peak RSS/time with test environment, known limitations, outputs validated,
deployment evidence only if observed/authorized, and next cloud-only action.
