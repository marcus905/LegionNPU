# Reproducing the Linux experiment

Read the safety limitations in the README first. Only model 82Y5 / MACN38WW / Ryzen 7 7840HS was tested. Do not use this as a daily boot solution. The exact tested source is preserved, including its original pre-test comments. No changes were made to it after validation.

## Build

Follow [local build and verification](build.md). Use only a binary matching the original SHA-256. Generated files contain local vendor reference data; do not redistribute them.

## Boot

Create a writable Ubuntu 26.04.1 live USB in ISO mode. Rename the original EFI/BOOT/BOOTX64.EFI to SHIMX64.EFI, put the built application at EFI/BOOT/BOOTX64.EFI, and leave GRUBX64.EFI and other Ubuntu files unchanged. Back up data and obtain recovery keys before changing Secure Boot. The experiment requires Secure Boot off.

The tested machine entered GRUB directly; the successful workaround was to press C at the GRUB menu and issue:

```
search --file --set=npu /EFI/BOOT/SHIMX64.EFI
ls ($npu)/EFI/BOOT/
chainloader ($npu)/EFI/BOOT/BOOTX64.EFI
boot
```

Check that the partition is the intended USB. Photograph preflight results. Confirm Y and then B only if all gates pass. If any gate fails, power off completely; do not boot another OS in the experimental session. The original source returns immediately on preflight failure, so an error may disappear. The tested enumeration handoff lets Linux allocate BARs; GNVS is untouched.

At GRUB, edit the Linux line to include `pci=realloc=on modprobe.blacklist=amdxdna`. For initial enumeration-only testing, additionally use `module_blacklist=amdxdna initcall_blacklist=amdxdna_pci_driver_init` (remove these for a subsequent manual driver test). Select Try Ubuntu, not Install. Avoid mounting internal drives.

Inspect lspci -nnvv -d 1022:1502, lspci -nnvv -s 00:08.2, the endpoint resource file, IOMMU group and kernel log. Load the standard driver manually with sudo modprobe -v amdxdna only after inspecting the prerequisites. Check /dev/accel/accel0. The device group was identity after binding; do not infer DMA isolation from the global translated default.

Install the Ubuntu userspace package libxrt-utils-npu, then run xrt-smi examine and xrt-smi validate -d 0000:07:00.1 -r all. The tests measure command latency and throughput, not arithmetic throughput. For numerical testing see the evidence and numerical procedure. Save logs before shutdown. Completely shut down, remove USB, restore Secure Boot.

## Limitations

Only one system and BIOS are validated. The global IOMMU policy was translated but group 28 reported identity. No claim of device-level DMA isolation. Suspend/resume, warm reboot, Windows, Secure Boot and baseline platform warnings are not validated. Experimental hardware initialization is not supported by Lenovo.
