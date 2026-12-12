# Development roadmap

## First alpha

Preserve the validated implementation and evidence. Verify source-only distribution and exact locally reconstructed artifact.

## Next Linux iteration

- Improve early preflight error visibility and explicit failure reporting, without weakening checks.
- Compare a stock boot's TSC/ACPI/AER/nouveau warnings with the experimental boot; validate repeated cold boots and power-management behavior.
- Determine why the group uses an identity domain; review SVA/PASID and DMA isolation with AMD maintainers. Do not force unsupported policy changes or disable IOMMU.
- Investigate an appropriately scoped early PCI/AMD platform quirk only with maintainer input. Prefer official firmware support.

## Secure Boot

The tested EFI application is unsigned. Explore owner-controlled signing and a trust-preserving boot chain in a separate experimental branch; MOK enrollment is not equivalent to adding a certificate to firmware db, and signing alone does not establish that the target boot path accepts the app. Do not bypass verification or remove existing keys. Document recovery implications and verify the resulting boot and trust state on actual hardware before claiming support.

## Windows

No Windows boot using the experimental initialization has been tested. Investigate OEM firmware resource and device discovery requirements, AMD driver compatibility and legitimate signing requirements before any live experiment. Do not load unsigned kernel drivers or disable HVCI to claim compatibility. Official firmware enablement is the preferred solution.
