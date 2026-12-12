# Evidence, 2026-12-11

The supplied numerical validation and filtered kernel log are preserved as text. XRT initial/repeated logs have terminal escape sequences and progress animation lines removed. All reported measurements, test outcomes and exit statuses are retained. The kernel logs are filtered, so absence of reported faults is not proof of system-wide stability. The repeated log records identity IOMMU group type. No full firmware dumps, machine serial numbers or support emails are included.

Numerical test: INT16 x INT16 -> INT32 GEMM, 256x256, three input patterns, 196608 exact output elements. Dispatch + wait only: 1.320, 0.920, 0.918 ms. See numerical-validation.txt for matching CPU/NPU SHA-256 outputs.

The Linux enumeration and driver initialization excerpts retain PCI topology and resource data, driver metadata, and selected kernel lines. Unrelated kernel messages, network addresses, driver signature bytes and author email were omitted. These are curated excerpts, not full raw logs. The original PCI state includes correctable and unsupported-request status bits, and group membership is not proof of DMA isolation.

[Offline build verification](build-verification.txt) records the source-only export's successful exact reconstruction from both input formats and negative checks. No new hardware run was performed.
