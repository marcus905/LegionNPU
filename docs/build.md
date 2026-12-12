# Local build and verification

This source-only research alpha omits five vendor-derived ACPI byte arrays. Use your own matching firmware's original binary DSDT and IVRS tables (e.g. copy /sys/firmware/acpi/tables/DSDT and /sys/firmware/acpi/tables/IVRS from an ordinary Linux boot, with appropriate permissions), or a local HWiNFO text ACPI export. Do not upload raw tables or generated source or EFI files.

Use Python 3, GNU Make, Clang and LLD. The historical toolchain was Swift LLVM clang/LLD 17.0.0, commit 10999b6d034fe318f3d56c83bddb6572593a8bb0. A different compiler may produce different bytes.

```sh
make verify ACPI_DUMP=/path/to/local.acpi
# or
make verify DSDT=/path/to/DSDT IVRS=/path/to/IVRS
```

The generator checks table signatures, lengths, checksums and five range SHA-256 hashes, then checks the exact reconstructed source hash. The build verifies the original executable hash. Do not proceed if any check fails. Do not weaken the gates.

Source SHA-256: b0c64e79a1bed455ce97cbb4f0d5ebb6d15ea54e9f6f203bec64928243d8f4e5

Original executable SHA-256: 898408f982e0015ff602874e4909466da9bc8a4d50f7b5fdaa246d6bb3a89187 (28672 bytes).

The source-preparation path is new packaging; hardware validation applies only to the exact historical binary. CI tests generator rejection and syntax with synthetic invalid reference data, not hardware. No vendor-derived binary is distributed. Generated files stay local.

See [Linux reproduction](linux-testing.md) and [security](../SECURITY.md).
