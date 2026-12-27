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

## Measured Task 003 evidence (2026-12-26)

[CI run 51981460952](https://github.com/Vishnu5540/DocForge/actions/runs/51981460952) at `e5f01dfc5d4ddcc43f148186db2fb2dc9c64c100`. Both platforms passed 46 regression tests (93% rounded core/engine coverage) and 12 resource tests, locked installation, startup and inventory collection. Ubuntu Chrome browser journeys passed. Initial lint failed on a regex alias; the follow-up commit corrects it and requires rerun. Both runtime/tooling security audits and distribution gates remained blocking.

- Installed Streamlit wheel: **281 static files on each platform**, including 238 JS, 3 CSS, 26 WOFF2, 10 PNG and one each of HTML, JSON, GIF and SVG. No source maps present. Exact SHA-256, sizes and paths are in the CI release-scope artifact. This is the potentially served installed static inventory, not a module-level bill of materials.
- Ubuntu browser samples: home 28 observed static paths; Combine, Clean and Compare empty workspaces 36 each. No exclusion claims from these samples.
- Installed native file counts: Linux 136, Windows 116. By package (Linux/Windows): charset-normalizer 2/2, markupsafe 1/1, NumPy 20/21, pandas 45/46, Pillow 26/8, protobuf 1/1, psutil 1/1, PyArrow 38/34, rpds-py 1/1, websockets 1/1. These are inventory file counts, not an independently verified executable dependency graph or bundle.
- No direct ImageMath/_imagingmath references reported in scanned DocForge or installed runtime Python sources outside Pillow itself on either runner. No proof of unreachability; no vulnerability suppression. Compatible stable Pillow installed/latest 13.0.0 on both.
- Ubuntu frontend collection: 881 collected notices of 933 candidates, 11 embedded/manual-review and 41 missing (52 unresolved; six newly collected). Windows does not repeat the npm collection.

### Prior 58 candidate outcomes

**COLLECTED (6):** `@types/d3-scale@3.3.5`, `@types/d3-time@2.1.4`, `@types/d3@3.5.53`, `@types/node@24.19.5`, `@types/pako@1.0.7`, `@types/unist@2.0.11`.

**REVIEW_EMBEDDED (11):** `@emotion-icons/material-outlined@3.14.0`, `@emotion-icons/material-rounded@3.14.0`, `@icons/material@0.2.4`, `agent-base@6.0.2`, `csscolorparser@1.0.3`, `https-proxy-agent@5.0.1`, `is-mobile@5.0.0`, `isarray@0.0.1`, `isarray@1.0.0`, `murmurhash-js@1.0.0`, `splaytree@3.2.4`.

**MISSING (41):** `@choojs/findup@0.2.1`, `@emotion-icons/emotion-icon@4.1.0`, `@emotion-icons/open-iconic@3.14.0`, `@mapbox/unitbezier@0.0.0`, `@toast-ui/editor@3.2.2`, `@toast-ui/react-editor@3.2.3`, `abs-svg-path@0.1.1`, `array-bounds@1.0.1`, `array-normalize@1.1.4`, `bitmap-sdf@1.0.4`, `brotli@1.3.3`, `cartocolor@5.0.2`, `client-only@0.0.1`, `color-alpha@1.1.3`, `color-id@1.1.0`, `color-normalize@1.5.2`, `color-rgba@2.4.0`, `cuint@0.2.2`, `detect-kerning@2.1.2`, `font-measure@1.2.2`, `format@0.2.2`, `gl-util@3.1.3`, `glslify-deps@1.3.2`, `has-hover@1.0.1`, `highlightjs-vue@1.0.0`, `is-svg-path@1.0.2`, `lz4js@0.2.0`, `native-promise-only@0.8.1`, `pick-by-alias@1.2.0`, `quadbin@0.4.2`, `react-easy-swipe@0.0.21`, `rehype-katex@7.0.1`, `remark-math@6.0.0`, `string-split-by@1.0.0`, `svg-path-bounds@1.0.2`, `update-diff@1.1.0`, `use-composed-ref@1.3.0`, `use-latest@1.2.1`, `viewport-mercator-project@7.0.4`, `weak-map@1.0.8`, `zstd-codec@0.1.5`.

Collected means a package-root or pinned upstream notice was retrieved, not approval of the complete hosted release. Embedded files need manual attribution verification; no source maps or browser samples establish candidate exclusion. CI artifacts are time-limited; reproduce from the locked environment and retain reviewed notices before publishing. No signed distribution approval, deployment, or owner policy amendment.


## Follow-up CI — verified corrected revision

[Run 51982072016](https://github.com/Vishnu5540/DocForge/actions/runs/51982072016) at `3e9acc69408c1c6f5545a417c66ae498d24d34eb` completed on both runners. Locked installs, Ruff lint/format, 46 regression tests (92.64% coverage), 12 resource tests, startup, inventory and notice artifact generation passed. Ubuntu regression 12.26 s / resource 6.47 s; Windows regression 11.80 s / resource 5.85 s. Both runtime and tooling audits failed on Pillow 13.0.0 CVE-2026-137940 and both distribution gates failed. Ubuntu reproduced the 6 collected, 11 embedded and 41 missing candidate results; both reproduced 281 static files with no source maps and no direct ImageMath references. No release gate bypassed. This evidence-only Markdown update does not trigger a new CI run under the existing paths-ignore policy.
