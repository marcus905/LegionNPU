CLANG ?= clang
LLD ?= lld-link
PYTHON ?= python3
ACPI_DUMP ?=
DSDT ?=
IVRS ?=
all: verify
prepare:
	mkdir -p build
	rm -f build/LegionNPU.efi build/LegionNPU.obj
	$(PYTHON) tools/prepare_source.py $(if $(ACPI_DUMP),--dump "$(ACPI_DUMP)",--dsdt "$(DSDT)" --ivrs "$(IVRS)")
build/LegionNPU.efi: prepare
	$(CLANG) --target=x86_64-pc-windows-msvc -ffreestanding -fshort-wchar -fno-stack-protector -mno-red-zone -O2 -Wall -Wextra -Werror -c build/LegionNPU.c -o build/LegionNPU.obj
	$(LLD) /subsystem:efi_application /entry:efi_main /nodefaultlib /machine:x64 /timestamp:0 /out:$@ build/LegionNPU.obj
verify: build/LegionNPU.efi
	printf '%s  %s\n' 898408f982e0015ff602874e4909466da9bc8a4d50f7b5fdaa246d6bb3a89187 build/LegionNPU.efi | sha256sum -c -
test:
	$(PYTHON) -m unittest discover -s tests -p test_prepare_source.py
clean:
	rm -rf build
.PHONY: all prepare verify test clean
