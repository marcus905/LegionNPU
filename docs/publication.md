# v0.1.0-alpha (proposed)

Source-only experimental Linux proof of concept for 82Y5 / MACN38WW. The historical binary reports 0.0.3-dev. Native PCI allocation, stock AMD driver, four passing XRT runs and 196,608 exact GEMM results. One machine only; Secure Boot off; identity IOMMU group; Windows and DMA isolation not established. No vendor reference arrays or precompiled EFI distributed. Read SECURITY.md and build.md before attempting. Publish as a pre-release after checking source preparation, artifact hash and clean history.

## Verification completed

Offline reconstruction and build verification passed on 2026-12-12 for both local ACPI input formats. The source and EFI SHA-256 values match the historical artifact. Negative checks rejected modified reference bytes and a modified template. The source commit's [CI run](https://github.com/marcus905/LegionNPU/actions/runs/48984738722) passed. See [offline build evidence](../evidence/build-verification.txt).

The repository is a separate clean-history source-only export. The final owner steps are to confirm the MIT license choice, review repository visibility, and create tag v0.1.0-alpha as a GitHub pre-release. No generated EFI, ACPI dump or third-party accelerator program should be attached. GitHub's automatic source archives are sufficient. This is not a legal determination of third-party rights, a production support claim or an additional hardware validation.
