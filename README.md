# DocForge

Combine, clean and compare spreadsheet data without an account. This branch is under review. See [current evidence](docs/STATUS.md) before considering deployment.

## Try a workflow

Choose a tool from the workflow selector and download the synthetic CSV. For reconciliation, also download the revised example. Upload the original first. Select **Inspect files** and confirm column names and counts.

* **Combine Excel & CSV** stacks records in upload order. Headers match after whitespace normalization and case folding. Rename ambiguous columns before processing. Strict mode requires matching column sets. Union inserts blanks. Source filenames have a batch index to prevent collisions. CSV export prefixes formula-like strings with an apostrophe and counts each escape.
* **Clean Excel** formats only selected columns. One conversion applies to the selection. Choose explicit date order or a decimal separator without grouping. Decimal results are exact text. Invalid conversions stay unchanged. Dedupe uses formatted values and retains incomplete keys. Changes includes up to 5,000 audit events. Preview shows up to 50.
* **Compare & Reconcile Excel** matches typed keys independent of row order. Select ID for the examples. Expect one added, one removed and one modified record. Missing keys go to Issues. Duplicate keys block export. Differences use shared columns only. Modified lists one line per changed cell, while Overview counts affected records. Numeric tolerance applies to numeric-looking non-key text too.

Review previews before Process. Download within 15 minutes. Reset before another task. [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Cloud guide](docs/DEPLOYMENT.md) · [Dependency review](THIRD_PARTY_LICENSES.md)

## Compatibility

Use rectangular UTF-8 CSV or plain XLSX tables. CSV rows count logical records, including multiline fields. Choose overrides for alternate encodings or separators. The default worksheet is first. Supply another name and inspect again to change it. Remove formulas, merges, links, embedded media, errors and macros before upload. Simple integer zero masks reconstruct displayed identifiers. Lost Excel digits cannot be recovered. Output workbooks rebuild tables. They do not preserve original styles, charts, sheets or formulas. Blank and empty cells may look identical in Excel.

The original core license awaits owner approval. No release or hosted service is offered by this PR.
