# Task 002 · Worker measurements

[GitHub Actions 51979679230](https://github.com/Vishnu5540/DocForge/actions/runs/51979679230) · Python 3.12 · 5371d3f07d6be9ced60fdf1b937d94b33be4407b

These figures come from the full suite, including Streamlit AppTest before the resource cases. The parent sampled combined RSS and temporary storage about every 40 ms, with a final sample after the worker exited. The timed portion covers staging through worker exit and artifact checks, excluding HTTP transfer. The second run restricted to resource tests has a different baseline and is not pooled.

Runner | Workload | Seconds | Baseline MiB | Peak RSS MiB | Temp bytes | Output bytes
---|---|---:|---:|---:|---:|---:
Ubuntu | Clean 10k | 0.705 | 211.3 | 261.1 | 3510513 | 272408
Ubuntu | Compare 10k pairs | 0.486 | 211.3 | 266.4 | 753180 | 32311
Ubuntu | Small CSV 1 | 0.269 | 213.8 | 262.6 | 7011 | 6456
Ubuntu | Small CSV 2 | 0.269 | 213.8 | 262.6 | 7012 | 6457
Ubuntu | 55 mixed files | 0.276 | 213.8 | 262.7 | 33032 | 7586
Ubuntu | 100k rows | 3.619 | 215.0 | 264.3 | 52643947 | 1991415
Windows | Clean 10k | 1.016 | 138.1 | 175.8 | 3575981 | 272434
Windows | Compare 10k pairs | 0.672 | 138.4 | 182.2 | 769698 | 32340
Windows | Small CSV 1 | 0.406 | 140.2 | 177.8 | 7114 | 6481
Windows | Small CSV 2 | 0.406 | 140.2 | 177.7 | 7114 | 6481
Windows | 55 mixed files | 0.5 | 140.3 | 178.3 | 26735 | 7609
Windows | 100k rows | 5.406 | 141.3 | 179.1 | 52185238 | 1991442

The monitor checks the 450 MiB admission guard, 550 MiB combined RSS ceiling, 100 MiB available-memory reserve, 250 MiB temporary space and 35 MiB output cap. The tests include a simulated RSS overrun with a real child, a real timed-out child, competing requests, and cleanup after a simulated permission error. The mocked memory cases do not consume hundreds of MiB to induce failure. These are polling guards. They cannot preempt a blocked input read or prevent every transient allocation. The host can still terminate a process.

## Previous phase baseline

[GitHub Actions run 51932970169](https://github.com/Vishnu5540/DocForge/actions/runs/51932970169) · Python 3.12 · efd81ba360c716ed8b10979ab9eb2f78ac8a2f9f

Full regression pass, including Streamlit AppTest before profiling. Each measurement samples the pytest process and its children at roughly 40 ms intervals. The baseline includes imported libraries. Disk is sampled inside the private job directory. Durations include staging, worker launch, processing and export verification. They exclude upload, browser rendering and download.

Runner | Workload | Seconds | Baseline MiB | Peak RSS MiB | Temp bytes | Output bytes
---|---|---:|---:|---:|---:|---:
Ubuntu | Clean 10k | 0.622 | 211.1 | 260.6 | 3547388 | 272407
Ubuntu | Compare 10k pairs | 0.405 | 211.1 | 266.0 | 800030 | 32310
Ubuntu | Small CSV 1 | 0.23 | 213.6 | 262.4 | 6990 | 6435
Ubuntu | Small CSV 2 | 0.231 | 213.6 | 261.9 | 3002 | 6435
Ubuntu | 55 mixed files | 0.239 | 213.6 | 262.4 | 34063 | 7564
Ubuntu | 100k rows | 3.325 | 214.8 | 263.6 | 52643947 | 1991396
Windows | Clean 10k | 0.968 | 137.9 | 176.2 | 3680797 | 272434
Windows | Compare 10k pairs | 0.672 | 138.2 | 181.5 | 800113 | 32340
Windows | Small CSV 1 | 0.39 | 141.2 | 178.3 | 7093 | 6460
Windows | Small CSV 2 | 0.391 | 141.2 | 178.3 | 7093 | 6460
Windows | 55 mixed files | 0.5 | 141.3 | 179.0 | 46535 | 7589
Windows | 100k rows | 5.234 | 142.4 | 180.5 | 28477479 | 1991422

The mixed batch contains 54 one-row CSVs and a two-sheet XLSX with one selected record. The row-limit case contains two columns. Clean trims every Team value. Compare expects 1,000 modifications and 9,000 unchanged pairs. Small combines use one row. The separate resource rerun starts with fewer imports and will differ.

A zero cgroup reading means unavailable here. Shared RSS can double count, sampling can miss transients and two repeats cannot establish long-run stability. These are standard CI hosts, not Community Cloud. No throughput, minimum capacity or deletion guarantee follows from these measurements.
