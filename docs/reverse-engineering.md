# Technical investigation: Phoenix NPU on Legion Slim 5 14APH8

## Scope and evidence

This is a research proof of concept for Lenovo machine type 82Y5, Ryzen 7 7840HS (CPUID 00A70F41), BIOS MACN38WW, and the particular 32 GiB configuration tested on 2026-12-11. The tested implementation is [source template](../src/LegionNPU.c.in), reconstructed locally with exact source SHA-256 verification. No BIOS flash, persistent NVRAM changes, ACPI modification or Linux driver modifications were required. All numeric register interpretations below are observations or reverse-engineering hypotheses, not official AMD specifications.

## Firmware analysis and initial state

Earlier comparative static analysis examined Lenovo Legion MACN38WW, Yoga MLCN26WW/28WW/37WW, XMG CORE16 N1.25A09 and Minisforum UM790 Pro 1.07/1.09. It suggested a platform policy in AmdNbioPei (module GUID 3924c33a-125e-40a8-8450-38c6671e021d) suppresses IPU availability on the Legion and skips related memory routing. The Minisforum setup contained an IPU control, but that setup variable is not transferable to Lenovo. SREP experimentation did not expose a working enablement option.

The earlier disassembly findings are a working hypothesis; original vendor images and annotated disassemblies are not redistributed here. A fresh independent firmware review is needed to establish exact control-flow provenance and whether the policy is intentional for all SKUs. The functional results establish a reversible firmware-initialization dependency on this machine, not Lenovo's motive or an entitlement to support.

The chainloader independently verifies AMD CPU/SMBIOS identity, host bridge 1022:14e8, downstream bridge 1022:14eb at 00:08.2 (bus 07), absent NPU function 07:00.1 (configuration reads FFFFFFFF), the expected existing sibling, closed bridge windows, TOP_MEM and TOP_MEM2, and the tested SMN baseline. Unrecognized configurations fail closed before target register changes.

## Hardware initialization

The tested program verifies resource ownership, temporarily reserves two 1 MiB test apertures, disables bridge command decoding and bus mastering, then restores the observed missing NPU routing and device exposure settings using exact baseline/readback checks. The five register transitions are in the source's addr/orig/want arrays; do not treat them as generic Phoenix initialization or copy them onto another platform. Additional topology, ACPI and PCI configuration checks are mandatory.

The exposed endpoint identifies as 1022:1502, class 118000, and exposes four memory BARs:

| BAR | Size | Type |
|---|---:|---|
| 0 | 512 KiB | non-prefetchable 32-bit |
| 1 | 8 KiB | non-prefetchable 32-bit |
| 2/3 | 256 KiB | prefetchable 64-bit |
| 4 | 256 KiB | non-prefetchable 32-bit |

Temporary BAR and bridge programming permits a read of the PSP status register. The integrated gate requires the read to succeed and return 80000000 (ready bit set). This is a read-only MMIO check, not an accelerator command. Test allocations are retained only when covered by live ACPI host-bridge resources; otherwise they are restored/released before handoff. The actual successful Linux logs show zero-address BARs at enumeration followed by Linux assignment.

Cancellation before handoff attempts verified rollback when safe; inconsistent state or return from the child loader requires complete power-off. Rollback is not guaranteed after unexpected faults. USB loader checks establish layout, not cryptographic authenticity. The tested app has two explicit user confirmations. Its early error return can be hidden by firmware fallback; on the tested system the GRUB chainloader command was needed to launch it.

## ACPI and IOMMU

The original DSDT declares GP18 at _ADR 00080002 and IPU under it at _ADR 1, corresponding to 00:08.2 and 07:00.1. No local _STA disables that IPU definition. The DSDT's PCI0._CRS builds its memory resource descriptors from GNVS fields (MB32, ML32, MM64, HMB1/2, HMM1/2, HML1/2). The code validates selected reference AML ranges and reads live GNVS only if it lies in ACPI NVS memory. It never writes GNVS.

The IVRS contains IVHD types 10h, 11h and 40h with device range 0003h–FFFEh, including requester 0701h. This confirms declared coverage, not DMA isolation. Linux assigned group 28; the global default policy was Translated but the NPU group's observed type after driver initialization was identity. PASID was enabled and MSI-X supported 16 vectors. Do not equate group membership or PASID capability with verified DMA isolation.

## Linux evidence

The first boot blacklisted the accelerator driver, permitting independent PCI allocation inspection. Linux assigned low BARs at C1D00000, C1DC0000 and C1D80000 and the prefetchable BAR at 860200000. On the next boot the in-tree amdxdna driver was manually loaded using the original distribution firmware amdnpu/1502_00/npu_7.sbin. The kernel reported initialization of amdxdna_accel_driver 0.7.0 and /dev/accel/accel0. The PCI and driver logs are [here](../evidence/linux-enumeration.txt) and [here](../evidence/driver-initialization.txt).

XRT 2.21.75 identified RyzenAI-npu1 with five columns and firmware 1.5.5.391. Four latency/throughput validation runs passed. Latency was 128–129 microseconds, command throughput 17,745–17,947 op/s (not arithmetic operations per second). A separate community-compiled Phoenix GEMM workload ran through direct XRT submission; all three 256x256 INT16 x INT16 -> INT32 outputs matched the NumPy CPU reference bit for bit: 196,608 elements, zero maximum absolute error, three successful command completions. See [numerical evidence](../evidence/numerical-validation.txt) and [workload provenance](numerical-testing.md).

## Outstanding questions

Only one physical machine has been tested. Secure Boot was disabled during the experiment. Windows, resume, warm reboot, long-term stability, and device-level DMA isolation are not established. Broader kernel warnings (TSC synchronization, ACPI and nouveau) need comparison with a stock live boot. PCI correctable/unsupported-request status bits were observed before driver loading; these must not be silently treated as a clean AER baseline. The filtered NPU logs contain no reported accelerator faults during validation, but cannot establish full-system stability.

The preferred permanent fix is supported Lenovo firmware initialization. An upstream Linux solution should be reviewed with AMD/PCI/IOMMU maintainers and run before device discovery and resource allocation. A driver-only probe quirk cannot bind a PCI function that does not enumerate.
