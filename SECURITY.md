# Security review

Treat all uploads as hostile. Only test synthetic data. Report issues privately to the maintainer using GitHub private vulnerability reporting if available. Do not post uploads, secrets or personal data in issues.

The application rejects unsupported archives and active workbook elements, scans XML with DTDs disabled and writes literal strings. Worker execution uses a separate Python process with a private directory and no shell. The worker is not an OS sandbox. No malware-free guarantee is made.

Admission allows one heavy job per server process. The uploader can allocate before admission. Sampling can miss spikes. Parent and child RSS can double-count shared pages. Cgroup readings are best effort. Output is capped at 35 MiB, job temporary data at 250 MiB and elapsed time at 30 seconds for inspection or preview and 120 for processing. The host can still terminate the app. Run only one server process per instance.

Block release until dependency advisories and license review are resolved. Do not disable audits to ship.
