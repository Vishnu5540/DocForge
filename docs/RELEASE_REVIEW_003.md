# Task 003 — Release scope review

**Draft; no release approval.** Baseline PR #1 head `f63de5714bd17031719adc418919a8cb3c504ba2`. Task 002 tested the three spreadsheet tools on Ubuntu and Windows (46 tests, 93% core/engine coverage). No application feature changes, dependency changes, deployment, offline packaging or Phase 2 in this task.

## Scope by delivery model

| Component | Hosted MVP on Linux | Future Windows standalone bundle |
|---|---|---|
| Python server wheels (NumPy, pandas, Pillow, PyArrow, etc.) | Installed and run on host; not delivered in spreadsheet download. Keep upstream notices and evaluate hosting-provider arrangements. | Redistributed if packaged; verify exact wheel/native contents, notices, source obligations, and VC runtime entitlement. |
| Streamlit browser JS/CSS/fonts | Browser receives assets; preserve applicable grants, copyright/attribution and source availability. Include all potentially servable static assets in review until proven otherwise. | Same obligations for browser assets; also Python/native distribution review. |
| CI-only packages | Not shipped in public application; preserve CI security checks, do not put tooling or notices into runtime lock unnecessarily. | Exclude dev environment from bundle. |
| Original DocForge code | Owner has not yet approved exact public license. Do not publish a license grant without approval. | Same; private extensions remain separate. |

The [Mozilla MPL FAQ Q17](https://www.mozilla.org/en-US/MPL/2.0/FAQ/#q17) distinguishes remote functionality from delivery of a software copy. Unmodified certifi is server-side under MPL-2.0; do not treat running it as automatically requiring licensing the application under MPL. If distributed later, retain its license and corresponding source information. The [GCC Runtime Library Exception](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html) is conditional and is not equivalent to unconditional GPL inheritance; the project's no-GPL rule still needs explicit owner interpretation for this bundled runtime. [Microsoft redistribution documentation](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files) concerns redistribution of runtime files, not a Linux-hosted service with no Windows binary deliverable. Keep Windows bundle hold open. These are engineering scope findings, not legal clearance or an amendment to project policy.

## Security

As reviewed 2026-12-26, [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) lists affected Pillow versions through 13.0.0 and no patched version. [PyPI Pillow](https://pypi.org/project/Pillow/) and CI's compatible stable-wheel check are the authoritative release inputs. Streamlit brings Pillow unconditionally; do not remove it from requirements only or use a vulnerable downgrade. Spreadsheet-only inputs, explicit CSV/XLSX validation and no image-upload or image-arithmetic feature reduce apparent exposure. The new static scan reports ImageMath references in the project and installed runtime Python sources, including potential dependency references; it is not exhaustive dependency reachability proof. No crash payloads or exploit executions. Both audits stay blocking until a stable fixed version is verified and full CI rerun.

## Evidence collection

The CI review collects exact installed Streamlit static-file path/hash/size, native runtime file path/hash, browser-observed loopback static paths for home and empty workspaces, available source-map package names, and the 58 Task 002 candidates with their updated notice statuses. Browser journeys are samples, not proof that lazy chunks never load; map name matches are not version or absence proof. Expanded notice discovery considers root notices and pinned upstream package subdirectories, retains embedded/nested grants for manual review, and never treats absence or a generic registry declaration as clearance. Original 933 registry declaration comparison and all distribution gates remain active. See `wheel-review/release-scope.json` and notice artifacts generated in CI.

## Remaining release gates

1. Verified patched stable Pillow package compatible with Linux/Windows locks; regenerate and rerun audits and tests. No suppression.
2. Review actual potentially served JS/CSS/font assets and candidate notices, retain full applicable texts and provide web attribution/source links. Without reliable bundle provenance, conservative candidates remain open. Review certifi/GCC policy, verify hosted provider terms; Windows redistributable packaging is separately deferred, not cleared.
3. Owner approval for core license and hosted validation; no deployment until security/distribution gates satisfied. Test real host capacity/concurrency and user workflows only after authorization.

CI evidence for this task will be recorded after the workflow completes. Historical Task 002 details remain in `docs/STATUS.md` and `THIRD_PARTY_LICENSES.md`.
