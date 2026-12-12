# Security and safety

LegionNPU is experimental privileged platform initialization, not a production bootloader or supported Lenovo fix. The only tested configuration is Lenovo 82Y5 / MACN38WW / Ryzen 7 7840HS. Do not run on other models or bypass its checks. Back up data and obtain recovery keys before changing Secure Boot. Use disposable live media, avoid mounting internal drives, do not install an OS during the experimental boot, and do not boot Windows in that session. Power off completely on failure.

The test used Secure Boot disabled; never bypass signature enforcement, clear TPM ownership or disable IOMMU to run this project. The global IOMMU default was translated, but the NPU group reported identity, so device-level DMA isolation has not been demonstrated. Workloads from third parties have not been independently audited. Do not use untrusted workloads. The original source includes strict baseline/rollback checks, but they are not a guarantee against hardware failure, hangs or corruption.

Report security problems privately to the repository owner via GitHub private vulnerability reporting if enabled. If unavailable, request a private reporting channel without posting exploit details, logs containing personal identifiers, recovery keys or vendor firmware. There is no supported stable release or guaranteed response SLA. Do not post device serials or full ACPI/firmware dumps in public issues.

See [technical report](docs/reverse-engineering.md) and [publication checklist](docs/publication.md) for limitations and release gates.
