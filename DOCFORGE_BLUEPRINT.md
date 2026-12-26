# DocForge — Detailed Product & Engineering Blueprint
Revision: 1.0 | Product decisions locked 2026-12-26 | Detailed companion to AGENTS.md

## 1. Mission and non-negotiables

Build DocForge, an original, polished 10-tool Excel/PDF automation suite for global
office workers and freelancers. Free hosted tools build trust and bring leads for
custom business automation. Do not clone competitors' proprietary visual designs.

- One public GitHub core, one Streamlit app, pure Python processing modules, Python
  3.12 on Linux cloud and Windows offline. Browser UI in English, international
  data/currency/date support. No database, accounts, subscriptions, ads,
  watermarks, API keys, paid APIs, external AI, or paid hosting in V1.
- Cloud development only: use the remote Codex workspace/GitHub PRs and free
  GitHub Actions where available. Never ask the owner to install a local IDE,
  Python, or run local commands to develop or test the project.
- Target Streamlit Community Cloud; public app on a free streamlit.app subdomain.
  Do not buy a domain, paid service, or provisioning resource.
- Recommend Apache-2.0 for original public core (owner must approve before
  publishing); separate future private modules, no AGPL/GPL runtime dependency.
  Open-source users can legally copy/reuse the core. Do not promise exclusivity.
- Optional free Windows run.bat after dependencies are installed, localhost only;
  future self-contained paid offline bundle remains out of scope. Never promise
  run.bat is a standalone offline installer. No authentication or paywall in core.
- No OCR in V1: detect likely scanned pages, explain limitations, allow digital
  pages to proceed explicitly. Do not implement Word-to-PDF, redaction,
  PDF-to-image standalone, macros, XLS/XLSB conversion, or AI extraction in V1.
- Privacy: cloud uploads are sent to the hosting server. Do not claim local-only,
  end-to-end encryption, zero retention, deletion instantly after download, or
  suitability for regulated confidential data. Recommend offline mode for sensitive
  content. No content telemetry, analytics SDK, external file upload, email capture,
  passwords in logs, or persistent user file storage.
- Prioritize correctness, clarity, capacity limits and graceful refusal over high
  feature count. Never advertise "100% accurate", "unlimited", or guaranteed speed.

## 2. Product roadmap and autonomous execution

Stage A is public MVP with exactly three released tools: Combine Excel & CSV, Clean
Excel, Compare & Reconcile Excel. Stage B completes the PDF utilities; Stage C
completes advanced tools. The final V1 has exactly ten functioning tools.

| Gate | Deliverables | Release condition |
| --- | --- | --- |
| P0 | Repo foundation, dependency lock, UI shell, limits, job isolation, synthetic fixtures | CI green, smoke app starts, no unfinished tool appears usable |
| P1 | Combine Excel/CSV, Clean Excel, Compare/Reconcile | correctness, memory, security, UI and cloud gates all green |
| P2 | Merge PDF, Split/Extract, Protect/Unlock, Compress | same gates for four new tools plus P1 regressions |
| P3 | PDF Tables to Excel, Batch PDF Invoices, Business Dashboard | same gates for all ten |
| P4 | release docs, Windows launcher, fresh install and packaging smoke, demos | Linux/Windows CI green and real cloud smoke; owner approves launch |

Run P0 then P1 in order. Stop at P1 release checkpoint with a working PR and
deployment instructions; do not implement P2/P3 until owner approves expansion.
Within each authorized phase autonomously implement, test, fix, document and
review. Do not ask the owner to make routine implementation choices. Ask before
scope drift, public licensing, external publishing, permissions, spending, or
destructive actions. Do not merge PRs, publish a production app, or create/charge
external accounts without owner authorization. A missing network/install/auth
capability is a blocker, not a pass; report the exact command and next cloud step.

At start of every task: read AGENTS.md, DOCFORGE_BLUEPRINT.md, docs/STATUS.md and relevant tests; inspect
git status; preserve existing owner changes. Start from branch or task workspace,
do not force push. Maintain docs/STATUS.md: completed phase, current commit,
test commands/results, failures, resource measurements, scope decisions, next
action. Commit small coherent changes. Run targeted tests then full regression.
Never mark done with unexplained skips, fake output, demo-only processing, broken
links, secrets, or untested claims. Record actual CI evidence and SHA, not invented
results. Use synthetic data only; no real customer records in GitHub.

## 3. Repository layout

Keep modules small; avoid framework duplication and custom frontend build tooling.

```text
docforge/
  AGENTS.md
  DOCFORGE_BLUEPRINT.md
  README.md
  LICENSE                       # pending explicit publishing decision
  THIRD_PARTY_LICENSES.md
  SECURITY.md
  PRIVACY.md
  CHANGELOG.md
  pyproject.toml                # pytest/ruff config; python >=3.12,<3.13
  requirements.in              # stage-specific direct pinned inputs
  requirements.txt             # fully resolved Linux deployment lock
  requirements-windows.txt     # resolved Windows lock, same direct pins
  requirements-dev.in          # pinned direct CI tooling
  requirements-dev.txt         # resolved dev lock for CI; platform markers if needed
  .gitignore
  .streamlit/
    config.toml
  app.py                       # only navigation/bootstrap; streamlit run app.py
  docforge/
    __init__.py
    core/
      __init__.py
      config.py                # immutable limits, profiles, features
      contracts.py             # typed request/result/artifact/report
      errors.py                # safe errors + codes
      validate.py              # file type, archive checks, size/cell/page
      names.py                 # output/ZIP filename sanitization
      resources.py             # RSS, job slot, output caps, cgroup-aware
      jobs.py                  # cross-session admission, process worker, timeout
      worker.py                # importable top-level worker entry point
      session.py               # UI session cleanup and result invalidation
      storage.py               # job-specific temporary/spooled files
    engines/
      __init__.py
      tabular/
        __init__.py
        reader.py              # streaming CSV/XLSX reader and schema
        schema.py              # column mapping, typed cells, values
        writer.py              # safe XLSX/CSV exports
        combine.py
        clean.py
        compare.py
        dashboard.py
      pdf/
        __init__.py
        common.py              # PDF validation, inspection, page ranges
        render.py              # lazy, bounded PDFium thumbnails
        merge.py
        split.py
        protect.py
        compress.py
        tables.py
      invoices.py
    ui/
      __init__.py
      home.py
      registry.py              # label, icon, phase, callable, description
      components.py            # shared upload, preview, results, reset, errors
      styles.py                # small accessible CSS if needed, no brittle DOM selectors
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
  assets/
    logo.svg                   # original vector mark; no unlicensed logos/fonts
    fonts/                     # only vetted redistributable fonts/license, when needed
  sample_data/
    README.md
    generated/                 # synthetic examples only
  scripts/
    generate_fixtures.py
    profile_jobs.py
    smoke_cloud.py
    check_licenses.py
    setup_offline.bat
  run.bat
  tests/
    conftest.py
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
    fixtures/                  # generated or vetted public/synthetic, not customer data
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
    workflows/
      ci.yml
      offline-smoke.yml
    dependabot.yml
```

Add files only when their phase is implemented. Do not create dozens of empty
placeholder modules or stub pages. Registry should omit unreleased tools from
active navigation; a discreet roadmap is allowed but not a fake button.

## 4. Dependencies and licenses

Initial verified-existence direct pin candidates (26 Dec 2026). They are NOT a
tested co-installation, full lock, security guarantee or permission to ship stale
libraries. Resolve in the actual cloud setup environment before implementation.
Prefer stable wheels for Python 3.12 on Linux x86-64 and Windows x86-64; do NOT
blindly install unreviewed prereleases/compilers or use unpinned latest in CI.

P0/P1 direct runtime input (requirements.in; start requirements.txt with this
exact list if needed for bootstrap, then replace with fully resolved lock):

```requirements
streamlit==1.69.0
pandas==3.1.2
openpyxl==3.1.5
XlsxWriter==3.3.7
psutil==7.2.2
defusedxml==0.7.1
```

P2/P3 runtime additions; final ten-tool direct input is the union of both blocks.
Add pypdf/pikepdf/PDFium/Pillow for P2; pdfplumber/ReportLab for P3.

```requirements
pypdf[crypto]==7.4.2
pikepdf==10.19.0
pypdfium2==5.14.0
Pillow==12.3.0
pdfplumber==0.11.10
reportlab==5.2.0
```

Dev direct inputs (requirements-dev.in; constrain to runtime lock when resolving):

```requirements
pytest==9.2.0
pytest-cov==7.1.0
ruff==0.17.8
pip-audit==2.10.1
pip-tools==7.7.0
```

Lock procedure: Python 3.12 venv in remote setup; resolve with pip-tools or an
equivalent deterministic resolver; linux lock includes all transitive pins
(cryptography, pdfminer.six, numpy, pyarrow, etc.). Generate Windows lock on
Windows CI, not by pretending Linux markers apply. Prefer hashes for all
downloaded wheels when tooling/deployment supports them; never falsely claim
hashed locks. Use a fresh install from each lock, pip check, import smoke tests,
pip-audit, compatibility and license audit. Audit both dev and runtime separately;
CI install dev dependencies under the runtime constraints. If pin unavailable,
incompatible, has a relevant known vulnerable version or lacks supported wheels,
select compatible fixed stable version, document reason and diff, re-lock and
re-run; do not downgrade merely to bypass a warning. If no acceptable fix exists,
block affected release. Use public PyPI only, not arbitrary indexes or scripts.
No network needed at runtime for processing. If restricted codex task environment
cannot resolve packages, use its approved setup phase or free GitHub CI; otherwise
record blockers and do not deliver an unverified lock.

Runtime dependency intent:
- streamlit (Apache-2.0), pandas (BSD-3-Clause), openpyxl (MIT),
  XlsxWriter (BSD-2-Clause), psutil (BSD-3-Clause), defusedxml (PSF license).
- pypdf (BSD-3-Clause) incl crypto dependency for AES; pikepdf (MPL-2.0,
  file-level copyleft; keep unmodified, satisfy applicable notices/source duties);
  pypdfium2 (Apache-2.0/BSD-3-Clause plus bundled dependency licenses);
  pdfplumber (MIT), Pillow (HPND), ReportLab (BSD-style).
- No PyMuPDF/Fitz, Ghostscript, OCR/Tesseract, LibreOffice, proprietary services,
  external CDN requirements, browser extensions, network fallbacks or GPL/AGPL
  dependency. Do not use external binaries except audited bundled wheel libs.
- License strings here are preliminary; verify actual wheel metadata, bundled
  qpdf/PDFium/other native components, optional dependencies, fonts, icons,
  attribution and notices before publishing and building a bundle.
  Generate THIRD_PARTY_LICENSES.md with resolved name/version/license/URL and
  required notices, review unknown/copyleft entries manually (MPL exception
  above), retain required license texts when redistributing. No copied competitor
  content. Owner has not yet given explicit permission to publish license, repo,
  deployment, donation payment link or other assets.
- Avoid Plotly or extra charting dependencies until justified; use Streamlit's
  charts plus XlsxWriter workbook charts. Only add new packages with a reason
  and pin/audit; no duplicated library for convenience.

## 5. Engine contracts: UI != processing

Keep engines importable without Streamlit; pure deterministic operations where
possible. Dataclasses or equivalent typed records:

- InputFile: stable per-job ID, safe display name, content type, size, seekable
  binary input/path confined to job workspace; do not trust extensions alone.
- Each tool has a typed options/request and validate/inspect/process interface.
  Inspect returns bounded metadata, schema and preview; process returns
  JobResult(status, artifacts, counts, warnings, metrics). Use explicit status
  success/partial/rejected/failed. Do not pass Streamlit UploadedFile into worker.
- Artifact: sanitized deterministic filename, MIME, actual size, and file-backed
  handle/path private to job. Worker owns output path; parent verifies output is
  within job dir, size/type before serving. UI never asks user for filesystem path.
- ValidationError / ResourceLimitError / UnsupportedDocumentError /
  WrongPasswordError / ProcessingTimeoutError / BusyError: stable error code,
  human title and next action. Catch specific parsing errors; sanitize unknown
  exception details, no raw input paths/values/passwords in user-visible errors
  or shared logs. Use generic error + safe event identifier for unexpected faults.
- Verify generated XLSX/PDF/ZIP by reopening/validating bounded outputs using
  independent parser where practical. Never mutate source documents.
- Workers may not use network, access outside job root, evaluate formulae,
  execute uploaded content, invoke shell with user strings or open remote links.
  Separate process limits failures; it is not a full hostile-code sandbox.
  Treat every upload as untrusted; use patched parsers and explicit rejection.

## 6. Resource policy and lifecycle

Community Cloud is shared/variable; official documented approximate February
2024 range: CPU 0.078-2 cores, RAM 690 MB-2.7 GB, storage up to 50 GB. Not a
reservation or SLA. Inactivity can hibernate apps. Set conservative caps below
as engineering starting limits; lower after actual profiling. Never assume a
multi-gigabyte file is safe just because uploaded bytes are small.

| Budget | Initial cloud limit |
| --- | --- |
| uploader per-file max | 25 MiB (XLSX additionally 10 MiB) |
| total uploaded data per job | 50 MiB; 100 files; 50+ small files supported |
| CSV | 25 MiB/file, 200 columns, 100k data rows total in job |
| XLSX | 10 MiB/file, 20 sheets/file inspected, 100k populated rows total |
| all tabular operations | 2,000,000 materialized cells/job; max 200 columns |
| archive preflight | 150 MiB expanded/file, 250 MiB aggregate; 10k entries/file; suspicious ratios rejected |
| worksheet dimensions | max 100k nonempty data rows, 200 used columns unless safely bounded range confirmed |
| single PDF/aggregate pages | 25 MiB/file; merge/split total <=500 pages |
| PDF tables / compression | <=50 / <=100 pages respectively |
| render | <=1 page at a time; max 1.5M pixels/thumbnail; 4 visible thumbnails |
| preview | <=100 rows x 30 visible cols or 1 image page |
| invoices | <=100 PDFs, <=1,000 line items/job, <=100/invoice, 2 MiB logo |
| output | <=35 MiB total/job, 35 MiB ZIP, one result/session |
| heavy processing | one shared worker globally; no unbounded queue |
| parent + children RSS | soft stop/admission guard ~450 MiB*, hard budget ~550 MiB* |
| worker deadline | 120s target hard kill; inspection 30s; short jobs target <5s |
| temp job data | <=250 MiB/job; <=2 min processing deadline; results expire <=15 min |
 
*Use MiB internally, measure actual app baseline, cgroup memory.current/limit
when available, OS and child RSS (with shared-memory caveat). Reserve at least
~100 MiB headroom below the measured/effective memory ceiling; if baseline
plus estimated work cannot fit, reject/lower limits. Soft/hard numbers are
provisional engineering guards, not guaranteed enforcement or availability.
The Streamlit uploader can allocate memory before server-side aggregate checks;
limits reduce accidental overload but cannot guarantee safety under abusive
client concurrency. Do not advertise production-grade availability or rely on
post-upload checks alone. If 100-file intake cannot be made safe, use guided
smaller batches or local-only for large jobs and explain the tradeoff; record
actual benchmark for 50+ small files before advertising it.

Offline profile: bind to 127.0.0.1, distinct config; user may choose larger
limits bounded by actual RAM/disk, not "unlimited"; default to cloud limits
until profiled. Keep same safety checks. No network processing/telemetry.

Required patterns:
1. Lazy import per engine; UI home must not eagerly import PDF renderers, report
   generators or large data sets; reuse shared UI dependency imports only.
2. Use seekable upload stream (rewind after inspect), small BytesIO for small
   data and SpooledTemporaryFile or actual temp file for larger input/output.
   Never repeatedly call getvalue() / bytes(), copy all files at once, base64 the
   whole PDF, serialize DataFrames between processes, retain per-page bitmaps,
   concatenate inside a loop, or use data.to_excel into multiple copies.
3. Use isolated private temp directories, random job identifiers, path sanitization,
   restrictive permissions where supported; one job per user and one global
   processing slot, nonblocking busy response. Shared lock is process-wide,
   contains only control/health state, never uploaded bytes or passwords.
   Gate expensive inspection as well. Update a bounded session registry for
   outstanding artifacts/size; reject jobs when aggregate budget is exhausted.
4. Run heavy parsing/processing in a spawned worker (Windows-compatible
   multiprocessing spawn or explicit subprocess argument list, no shell).
   No Streamlit imports in worker, pass paths + validated options via restricted
   IPC, pass secrets privately (not argv/env/log). Use top-level guarded entry,
   small messages, timeout, psutil child-tree RSS monitoring and kill/join on
   overrun. Use tested OS-level caps where applicable, not untested RLIMIT_AS
   against NumPy mappings. Clean up on failure, timeout, reset and completion.
   OOM kills can still terminate the entire hosting process; do not promise
   recovery. Collect bounded errors, release locks, do not infinitely retry.
5. Stream CSV with csv module/chunks; openpyxl read_only and write_only with
   close(); do not trust declared dimensions, check actual iteration and bounds.
   Use pandas only for bounded operations after admission; choose algorithms
   with bounded working memory. XlsxWriter constant_memory mode write in row
   order where compatible with required styling. Reuse finite style objects.
   ZIP output written sequentially; enforce compressed and uncompressed size.
6. One output per session, invalidated on input/options change and reset.
   Use st.session_state only for session-specific bounded UI state/results.
   Never st.cache_data/st.cache_resource on uploads, passwords, DataFrames or
   generated files. Caching may be used only for immutable public assets or
   global resource control (no per-user data). Reruns never redo processing.
   On download, use non-rerun action/fragment when supported by pinned Streamlit.
   Streamlit may retain download bytes; cap output and account for this.
   Clear result references on reset, remove temp files; periodic TTL cleanup
   for orphaned inactive sessions, with active job exclusion. Do not claim
   guaranteed immediate deletion when tabs close/crash. Document residual host
   and browser behavior accurately.
7. Use st.file_uploader type filter plus server validation. .streamlit/config.toml
   should set server.maxUploadSize=25, disable usage stats (browser.gatherUsageStats
   =false), keep XSRF/CORS protections enabled, avoid verbose user tracebacks,
   set theme. Do not disable browser security or add bespoke HTTP server.
8. Never expose filesystem paths, raw traceback, document previews beyond
   explicit preview bounds, hidden debug routes, or upload content in logs.
   No persistent storage on ephemeral cloud disk; clean up with context managers
   and a scoped TTL sweeper only inside DocForge's work directory.

## 7. Input and output safety

- Allow only .xlsx and .csv tabular inputs; validate actual signatures and
  archive structure for ZIP-based XLSX. No .xlsm/.xlam/.xls/.xlsb, .zip user
  archives, macros, encrypted workbooks or unsupported formats. Warn clearly.
  Inspect ZIP central-directory sizes/count/ratio, reject traversal/symlinks,
  reserved device names, oversized individual/aggregate expansion, unexpected
  nested archives and oversized XML; validate actual decompressed sizes and
  bound reads (metadata can lie), use hardened XML (verify defusedxml integration
  and external entity restrictions), do not extractall.
- Parse CSV explicitly detect BOM, default UTF-8/UTF-8-SIG; offer safe explicit
  choices for delimiter/encoding, no lossy replacement or silent guessing.
  Handle multiline quoted fields, duplicate headers, ragged rows, malformed
  Unicode. Reject suspicious huge fields and bound csv.field_size_limit.
- Workbooks with external links/macros, unsupported formula cells, merged
  headers or corrupted dimensions produce explicit warnings/rejections.
  No formula evaluation/recalculation. Spreadsheet output treats untrusted
  string starting with =, +, -, @, tab/CR or leading-whitespace equivalent
  safely as literal text (XlsxWriter strings_to_formulas=False,
  strings_to_urls=False + write_string; configure equivalent openpyxl path).
  CSV exports neutralize formula injection per documented policy (e.g. leading
  apostrophe on dangerous text) and report affected cells; do not alter typed
  numeric values. Test actual cell data types and round trips.
- Preserve identifiers as strings, "000123", long account/SKU numbers, decimals,
  date distinctions, null vs empty, Unicode and original case unless user opts
  in. A numeric Excel cell with a simple zero-format can be reconstructed
  explicitly with documented rules; Excel already losing digits is irreversible,
  never fabricate missing digits. Use exact Decimal for money, not binary floats
  where correctness matters; protect Excel numeric precision >15 digits.
- Original sheets/styles/charts/formulas aren't guaranteed preserved: exports are
  new tabular workbooks, not edits to whole original workbook. Inspect formula
  presence; default literal formula text or reject with next action, clearly
  disclose cached-value mode as potentially stale when offered. No silently
  blanking formulas. Synthetic labels and source metadata use collision-free
  names and display name only, not actual local paths.
- Validate PDF header, bounded page count and decompression risks; reject
  unsupported corrupted/interactive/XFA or form-heavy/active-content cases if
  safe handling unverified. Never execute JS or open external actions. Warn that
  modifying signed PDFs invalidates signatures; require confirmation or reject.
  Detect encryption and ask password only when relevant. No password guessing.
  Do not claim PDFs are malware-free or sanitized. Reject suspicious structures
  when detectable; parser errors/timeouts must not reveal details.
- For image logos/preview, verify format and dimensions before decode, use
  bounded pixels and Pillow decompression bomb protection, no SVG uploads.
- Sanitize filenames (Unicode normalize, basename, no controls/path traversal,
  Win reserved names, length cap, unique suffixes and ZIP entries). Use safe
  Content-Disposition filename and correct MIME. No external URLs or arbitrary
  HTML from input fields; escape ReportLab markup.
- Failure is atomic by default: no misleading download of partial results;
  partial only with explicit user consent, skipped-record list and clear
  counts. Output filenames include tool-purpose and optional safe base.
  Never overwrite original or silently discard data.

## 8. UI and killer workflows

Design a restrained original business dashboard: navy/indigo accent, neutral
surfaces, strong typography, whitespace, clear icons and accessible contrast.
Main title and one short promise, grouped Excel & Business / PDF navigation,
mobile-friendly single column, sensible labels and keyboard focus. No fake
ratings, unnecessary numbers, decorative badges, forced account or competitor
clone. Prefer native Streamlit components; lightweight original mark only.
No custom drag widgets until accessible native controls and smoke tests pass;
drag/drop upload is NOT drag-to-reorder. Avoid fragile injected CSS/DOM hooks.

Every page: (1) upload + concise limits/privacy notice + synthetic example,
(2) inspect/preflight and options with meaningful preview; explicit Process,
(3) summary, warnings, output filename and primary Download, clear/reset.
Status and progress meaningful (no invented percentages). Disable processing
until valid, busy/timeout/retry message, no full reset on every rerun. Display
source counts, excluded counts and user choices. Help copy in plain English.

### 1 — Combine Excel & CSV (MVP HERO)
Engine tabular/combine.py; openpyxl/csv + bounded pandas + XlsxWriter.
- Multi-file XLSX/CSV support, 50+ small files within caps; per-file sheet/header
  selection with "same sheet/header for all" and overrides. Inspect source names,
  headers, row counts/estimates; detect encoding/delimiter/header anomalies.
- Smart header mapping by exact/normalized names; preview mapping; duplicate
  or ambiguous names require explicit mapping; never fuzzy-automerge silently.
  Default strict common schema; user-confirmed union with missing columns blank;
  allow reorder, explicit source filename + sheet + row provenance.
- Stack records sequentially, preserve text identifiers; report skipped files
  and data issues. Default fail atomically, opt-in partial; new combined XLSX
  plus Summary/Issues tabs and optional bounded CSV.
Killer UX: 50+ files in one workflow, editable column mapping preview, traceable
results with skipped-file report. Typical output docforge_combined.xlsx.

### 2 — Clean Excel (MVP)
Engine tabular/clean.py.
- Inspect one selected worksheet/CSV; explicit operations (trim whitespace,
  normalize whitespace/case, remove fully empty rows, explicit dedupe key/keep
  first or last, selected date/number formats with locale/ambiguity checks).
  No default destructive dedupe or number conversion; user opts in per column.
- Preview changed cells and affected count/sample, explain proposed transformations;
  diff-based audit tab with source row, col, reason, before/after bounded to
  output cap; if full audit exceeds cap, clearly report summary/sample.
- Missing dedupe keys are not deduplicated by default; identifiers remain text.
  Allow reset/reapply from original. Export Cleaned + Changes + Summary.
Killer UX: reversible-by-design original remains untouched, precise per-column
rules, before/after audit. Output docforge_cleaned.xlsx.

### 3 — Compare & Reconcile Excel (MVP)
Engine tabular/compare.py.
- Two files, choose sheets, map headers, one or composite matching keys.
  Preview uniqueness, missing keys, duplicates; block ambiguous joins rather
  than Cartesian multiplication. Missing keys report separately, key values
  retain leading zeros. Key normalization is explicit opt-in.
- Compare stored types consistently; configurable explicit case/whitespace/date
  handling and numeric tolerance (default exact). Row ordering alone is not
  change; classify Added/Removed/Modified/Unchanged, per-cell before/after.
  Report schema differences and unmatched/invalid records. Deterministic order.
- Export Overview, Added, Removed, Modified, optional Unchanged, Issues sheets.
  Color-highlight changed cells with labels too (not color alone).
Killer UX: composite-key matching, comparison preview/counts, clear color-coded
audit workbook. Output docforge_comparison.xlsx.

### 4 — Merge PDF
Engine pdf/merge.py with pypdf, PDFium thumbnails if safe.
- Multiple documents, show count/size/page counts; stable up/down and move
  to first/last reorder, page range/90-degree rotation options; optional true
  sortable component only after UX and license checks.
- Reject unsupported encryption/forms or request known password appropriately,
  confirm signed-PDF caveat. Output page order deterministic; reopen verify count.
- Preview limited thumbnails; preserve vector text/images where supported,
  no rasterization, no silent content drop. Warn bookmarks/forms/metadata
  limitations. Output docforge_merged.pdf.
Killer UX: easy reorder and page counts, visual preview, correct order and
meaningful filename.

### 5 — Split & Extract PDF
Engine pdf/split.py with pypdf.
- Range grammar (1-based positive pages, inclusive 1-3,5,8-10; trim whitespace,
  reject invalid/out-of-bounds/reversed ranges; explicit duplicate/reorder
  semantics). Modes extract to one, each selected page, split by N pages or
  explicit range groups. Unambiguous file count and include order preview.
- Page thumbnails bounded. Verify output page counts/order. One PDF or ZIP
  with names source_pages_001-003.pdf and collision-safe names.
Killer UX: forgiving range UI with specific errors, visual selection,
batch ZIP output and expected count before processing.

### 6 — Protect & Unlock PDF
Engine pdf/protect.py using pypdf[crypto] (or validated pikepdf if required).
- Protect: require non-empty password + confirmation, AES-256 encryption,
  clear password/compatibility notice. Generate strong owner password in memory
  if relevant and do not disclose/log it. Do not silently use RC4.
- Unlock: only with authorization and correct existing password; no brute
  force/restriction bypass; safe wrong-password error. Optional batch only
  within caps and with per-file password handling, no persistence.
- Verify output encryption status and password actually works; do not retain
  passwords in session result, log, temp filename, IPC logs or traceback.
Killer UX: clear protect/unlock modes, validation and verification, immediate
download without sensitive retention claims. Names source_protected.pdf /
source_unlocked.pdf.

### 7 — Compress PDF
Engine pdf/compress.py with pikepdf/qpdf + Pillow if optional quality mode proven.
- First ship true lossless optimization (stream/object compression, safe
  structural optimization). Verify page count, text/vector preservation, basic
  render equivalence on fixtures. Do not rasterize entire pages.
- Optional light/balanced/strong image-only downsampling only if image colorspace,
  masks, alpha, transforms and quality cases pass tests; otherwise expose only
  supported lossless mode with honest copy. Preserve searchable text and vector
  content. Do not drop signatures/metadata without explicit warning/consent.
- Show source vs output sizes and percentage. If no savings or output larger,
  offer original and explain already optimized. Compare bounded page previews;
  disclose lossiness and known limitations. Output source_optimized.pdf.
Killer UX: actual size savings, preview and transparent modes, no larger result.

### 8 — PDF Tables → Excel
Engine pdf/tables.py using pdfplumber; render only selected page with PDFium.
- Page inspection: likely scanned/no-text or mixed-document detection, select
  digital pages; no OCR and no false promise. Show ruled vs text-based extraction
  options, bounded preview and manual column/row/header correction.
- Multiple tables/pages to separate sheets by default, optional concatenate
  compatible schema after preview; repeated headers removed only with confirmation.
  Preserve extracted strings/row provenance, show suspicious/empty rows/table
  failures, human review notice. No silent hallucination/missing-data repair.
- Editable bounded preview, export selected tables + Issues/Source tabs;
  larger result preview sampled and user informed. Output source_tables.xlsx.
Killer UX: side-by-side PDF selected page/table, adjustable detection,
edit-before-export and clear scanned-page explanation.

### 9 — Batch Branded PDF Invoices
Engine invoices.py using ReportLab, Pillow and tabular reader.
- Download synthetic template with invoice_id, customer, line_description,
  quantity, unit_price, tax_rate, date, currency; map required fields; multiple
  line items per invoice, duplicates validated, invalid/missing entries highlighted.
  Global currency ISO code, optional company data/logo/address/notes, explicit
  decimal rounding and tax rules; no government/tax-compliance guarantee.
- Preview one sample; verify consistent metadata per invoice, totals and page
  flow, handle long text and explicit font coverage. Embed vetted fonts when
  needed; test supported Latin scripts and document unsupported scripts; do not
  silently replace glyphs or claim worldwide script coverage.
- Produce printable PDFs with unique safe invoice filenames + ZIP + generation
  summary. Explicitly show skipped invalid invoices on opt-in partial.
Killer UX: ready-to-use template, branded preview, 100-invoice batch download.
Output docforge_invoices.zip.

### 10 — Instant Business Dashboard
Engine tabular/dashboard.py, bounded pandas, Streamlit charts, XlsxWriter.
- Upload one XLSX/CSV, select sheet, map date/amount/category and optional
  quantity/currency. Detect candidate columns but user confirms. Invalid/ambiguous
  values are reported; never combine mixed currencies without grouping/explicit
  conversion supplied by user, no external FX. No guessing fiscal/calendar dates.
- Interactive date/category filters with KPI (total, transaction count, average,
  optional units), category ranking, monthly trend, data-quality counts. Use
  true Decimal for amount calculations and non-misleading chart axes.
- Download workbook with overview/summary/trend/category/rejected summary and
  charts, consistent values and labels. Export uses same filtered dataset.
Killer UX: automatic mapping suggestions, instant filtered insights,
ready-to-share Excel report. Output docforge_business_report.xlsx.

## 9. Testing and definition of done

Configure pytest markers: unit, integration, slow, resource, windows, cloud.
Use synthetic deterministic fixtures (seed fixed); no external paid APIs, downloads
or customer data in core tests. Fixture PDFs contain known page labels/table cells/
images generated with approved libraries. Test independent expected values; not
only "file exists". Use pytest tmp_path and close all handles; tests exercise
repeat reruns, negatives, abort, and end-to-end output reopen.

| Area | Required tests |
| --- | --- |
| Validation/security | signature spoof, corrupt/bad XLSX/CSV/PDF, ZIP bomb/traversal/oversized XML/entries, unusual filenames, malicious formulas, cached formula warnings, external links, input/output/file/cell limits, no raw stack, escaped markup |
| Shared jobs | timed-out/failed child killed, job lock released, busy from second session, no user A artifacts/password/preview in B, stale output invalidation, TTL cleanup, cancelled/failed cleanup, memory cap rejection, safe artifact paths |
| Combine | 55 small mixed CSV/XLSX fixtures, multiple sheets, strict vs union, mismatch, duplicate normalized headers, source traceability, Unicode/BOM/delimiter, ragged rows, leading zeros, long IDs, partial vs atomic and count reconciliation |
| Clean | selected-column trim/format, dedupe key/keep rules, null/blank semantics, invalid dates, decimal/locale ambiguity, exact before/after audit counts, nonselected cells unchanged, original file unchanged, formulas safely represented |
| Compare | unchanged after shuffle, added/removed/modified, mapped schema, composite keys, duplicate/missing keys blocked or flagged, typed comparison+tolerance, leading zeros, color/status labels, counts match output |
| Merge/split | known pages/order/rotations, range grammar boundary cases, duplicate policy, ZIP names/counts, encrypted/corrupt/signed/unsupported cases, all output PDFs reopened |
| Protect | AES-256 verified, correct/wrong/empty password, confirm mismatch, encrypted source authorized handling, unlock roundtrip, no secrets in logs, output parse |
| Compression | compressible image and already optimized PDFs, output smaller or original, no rasterization, page count and known text/graphics preserved; quality mode fixtures if exposed |
| Tables | ruled/borderless known tables, multiple pages, continued headers, mixed/scanned/no-text, empty tables, user-edited cells, all counts/values and output schema |
| Invoices | grouping, exact decimal rounding/totals, tax/currency, logo, Unicode support, long text pagination, wrong/missing fields, output extract text and ZIP filenames |
| Dashboard | exact totals/average, category/date filters, malformed dates/numbers, mixed currencies, chart data matches workbook, empty dataset |
| UI/offline | Streamlit AppTest navigation/render/safe error and result reset; synthetic upload processing via engine/integration seams if AppTest can't upload; browser UI smoke on small and narrow viewport; offline binds localhost and no external transfer |
| Capacity | measure baseline and parent+child peak RSS, output/disk bytes, elapsed; 55 small files plus near-limit cases, concurrent clients, repeated jobs and expiry, oversized input and timeout; no OOM in release test envelope |

Coverage target >=85% for processing/core modules; require 100% pass for critical
correctness, security and resource-limit suite; coverage alone is insufficient.
At P1/P2/P3 gate: every in-scope engine test and no unexpected skips; no hardcoded
sample output; open/download and validate real generated artifacts; run all prior
regressions. Tests verifying unimplemented tools are added with the feature,
not permanently skipped. Manually examine sample end-to-end UX and record
observed actual outputs/screenshots where available, no fake screenshot.

Expected developer commands (run in cloud, not on owner's PC):
- python -m pip install -r requirements.txt
- python -m pip install -r requirements-dev.txt (under runtime constraints)
- python -m pip check
- python -m ruff check .
- python -m ruff format --check .
- python -m pytest -q
- python -m pytest --cov=docforge.core --cov=docforge.engines --cov-report=term-missing --cov-fail-under=85
- python -m pytest -m resource -q
- python -m pip_audit -r requirements.txt
- python -m streamlit run app.py --server.headless true

CI matrix: Ubuntu + Windows, Python 3.12, fresh locked install, lint, unit and
integration, coverage, dependency audit and license review, startup smoke.
Resource tests scheduled/local-cloud on representative capacity with measured
results, not brittle strict timing on variable shared runners. Use lock-aware
caching only for public dependencies. Pin GitHub Actions to reviewed commit
SHAs where practical; minimal permissions; avoid pull_request_target with
untrusted PR code. Use free runner allowance only. Test no secrets or user docs
are committed. Public CI logs must never include user records.

Performance gates (targets, not claims): representative small jobs <5 seconds
on measured warm environment; 55 small-file combine succeeds within configured
limits, no repeated memory growth beyond tolerances established from baseline,
one heavy job at a time, timeout/limit errors understandable. Simulate minimum
published capacity where possible, verify real Community Cloud smoke with
synthetic files, report observed peak memory/latency not guarantees. If real
deployment cannot be tested, call it "CI-tested, deployment unverified", not
production ready.

## 10. Deployment and offline

Develop using Codex cloud connected to a GitHub repo (browser authorization by
owner if needed). Set up Python 3.12 and approved package install access in
cloud environment setup; remote workspaces may have restricted internet.
Do not request secrets in prompts. GitHub is source of truth. Use PRs, review
diffs, check exact CI status; deploy only a reviewed branch; no local process.
Owner can use browser to create free repo/connect Codex and Streamlit accounts.
Repository name suggestion docforge; owner selects final URL/name availability.

Streamlit Community Cloud: connect GitHub account; create app using approved
repo, branch and app.py, select Python 3.12 in Advanced settings (before deploy),
use free streamlit.app URL if available; no secrets required for V1. Verify
startup and smoke all released tools using synthetic fixtures. No claim deployed
without observed URL and app smoke; document cold-start/hibernation and limits.
No paid upgrades; if free tier cannot support workloads, tighten quotas, direct
users to offline edition or defer expensive features. Review platform terms
for intended commercial lead-generation use before public launch.

Windows run.bat: require installed Python 3.12 and prepared .venv; no silent
pip install or network activity. setup_offline.bat optionally creates venv and
installs Windows lock once with internet, explicit explanation and readable
failures; run.bat thereafter runs streamlit on localhost, with usage stats off,
no auto download of dependencies/fonts. Document user exit, uninstall/delete,
where temp files may exist. CI must exercise launch and health response on
Windows, not claim full offline guarantee if only Linux tested. Future standalone
bundle built in cloud Windows CI with reviewed licensing and distribution terms;
separately smoke on clean Windows machine/runner, no paid signing/release
promises. Users can download ZIP/repo using browser; owner need not install it.

## 11. Distribution and business plan (docs/DISTRIBUTION.md)

Position: "Combine, clean, and compare spreadsheets without accounts or
copy-paste." Hero is Combine 50+ Excel files (within measured limits).
No advertising spend or purchased engagement. Start with the three Excel tools;
publish actual recorded run with synthetic sample files, no fabricated timing.

Three short demos, each ~20 seconds:
- Combine: 0-4s show many sample files, 4-9s upload, 9-16s schema and count,
  16-20s download and source-file column.
- Clean: show IDs with whitespace/duplicates, choose rules, see before/after,
  download audited workbook.
- Compare: same sheet reordered plus changed/new records, choose ID, show
  matched classifications and color-coded download.

First 100 genuine users are outreach targets, not forecasts:
- 25 via personalized LinkedIn replies/short posts for office workflows,
- 25 via Excel/office-productivity communities (Reddit r/excel and relevant
  forums; answer real questions, check rules, ask permission before posting),
- 20 via freelancers' existing networks and opt-in direct demos,
- 20 via college, alumni and local/remote office staff contacts,
- 10 via GitHub README, relevant open-source/launch directories.
Aim for 10 meaningful interviews, 3–5 qualified customization inquiries, and
one paid pilot, but no guaranteed outcomes. Ask testers where the workflow
failed; improve one issue at a time. Do not spam or solicit fake votes/reviews.
Use synthetic data clips. Collect voluntary non-sensitive feedback; no invisible
tracking or required registration. Track voluntary feedback and outreach counts
manually, not uploaded content. Do not promise exact user counts without evidence.

Single unobtrusive in-result CTA if owner supplies a real contact address/link:
"Need this workflow customized for your business? Contact us."
Until owner provides validated contact details, omit CTA/link; no fake contact,
payment link or email form. Custom projects priced by scope; optional voluntary
donation and paid offline installer later with owner approval. Do not make
downloads conditional on payment or lead capture.

## 12. Reference docs and handover

Authoritative docs to re-check when implementing:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
- https://docs.streamlit.io/develop/api-reference/widgets/st.download_button
- https://docs.streamlit.io/deploy/concepts/dependencies
- https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex
- https://pypi.org/ (official package project pages and version metadata)
- https://github.com/pypdfium2-team/pypdfium2
- https://github.com/pikepdf/pikepdf
- https://github.com/py-pdf/pypdf
- https://github.com/jsvine/pdfplumber

At each gate final report: scope shipped/not shipped, repository branch/commit,
actual test commands/counts, CI links if observed, resource benchmark with
environment, known limitations and security/license report, output examples
verified, deployment evidence if authorized, next cloud-only action. No
application deployment, purchases or publishing beyond the current authorized
task. If owner asks for all phases at once, honor phase gates and quality checks
rather than collapsing them into one unverified result.
