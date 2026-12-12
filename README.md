# LegionNPU

Experimental UEFI enablement of the firmware-disabled AMD Phoenix XDNA NPU on Lenovo Legion Slim 5 14APH8 (82Y5).

**Source-only Linux research alpha. One machine tested on 2026-12-11. Not an OEM-supported fix or daily-use bootloader.**

The tested single-USB chainloader (0.0.3-dev) exposes PCI device 1022:1502 before Linux enumeration without BIOS flashing, ACPI modification or custom Linux drivers. Linux allocates resources and the stock amdxdna driver initializes the accelerator.

| Tested component | Value |
|---|---|
| CPU | Ryzen 7 7840HS |
| BIOS | MACN38WW |
| OS | Ubuntu 26.04.1 LTS live |
| Kernel | 7.0.0-30-generic |
| NPU | 0000:07:00.1, RyzenAI-npu1, five columns |
| XRT | 2.21.75 |
| Firmware | 1.5.5.391 |
| Secure Boot | Disabled during experiment |

Four XRT validation runs passed (128–129 us latency, 17,745–17,947 command op/s). Three 256x256 INT16 x INT16 -> INT32 GEMM tests matched all 196,608 CPU reference elements exactly. See [evidence](evidence/) and [technical report](docs/reverse-engineering.md). Command throughput is not arithmetic throughput.

## Build locally

The source template omits 1,438 bytes of vendor-derived ACPI references. The generator reconstructs the original source using the user's own matching tables, validates all five range hashes and the exact source SHA-256, then the Makefile verifies the original EFI SHA-256. No prebuilt EFI or raw tables are distributed.

**Reproducibility verified on 2026-12-12:** both the original text ACPI export and binary DSDT/IVRS inputs reconstructed the historical 35,847-byte C source and rebuilt the original 28,672-byte EFI with matching SHA-256. See [offline build evidence](evidence/build-verification.txt).

Read [local build and verification](docs/build.md) and [Linux reproduction](docs/linux-testing.md). Only use a hash-matching artifact. Do not bypass checks.

## Safety

Read [SECURITY.md](SECURITY.md). Only one exact configuration has been tested. Secure Boot was disabled; Windows, resume, warm boot, independent reproduction and daily-use stability remain unverified. The NPU group reported identity despite the global translated default, so DMA isolation is not established. Do not disable IOMMU protection. Use disposable live media, avoid mounting internal drives, and power off completely before restoring Secure Boot. Third-party accelerator workloads are not independently audited.

## Documentation

[Technical investigation](docs/reverse-engineering.md) · [Numerical test](docs/numerical-testing.md) · [Provenance](docs/licensing.md) · [Roadmap](docs/roadmap.md) · [Release notes](docs/publication.md)

Project-authored code and documentation are MIT-licensed. Third-party material is not relicensed.
