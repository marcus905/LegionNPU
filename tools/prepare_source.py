#!/usr/bin/env python3
"""Reconstruct the exact historical source from local matching ACPI tables."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

MARKER = "/* @LOCAL_ACPI_REFERENCES@ */"
SOURCE_SHA256 = "b0c64e79a1bed455ce97cbb4f0d5ebb6d15ea54e9f6f203bec64928243d8f4e5"
SPECS = (
    ("ref_gnvs_prefix", "DSDT", 0x97b, 8, "a86d8d0188c515c47548f0bd6ef8ddb91ff66130b4828aa73a3e2fb81174d73d"),
    ("ref_gnvs_suffix", "DSDT", 0x987, 411, "35f7297f6a68a16fdbb0b8d81206d84fc0650c54da22ab7f691f874287258caa"),
    ("ref_crs", "DSDT", 0x25b5, 384, "9b9be8edd59d4fe40731991992f73a99361e7441439cd9597ef38a48e23834a9"),
    ("ref_ipu", "DSDT", 0x498d, 227, "b79c31c40aaf122011ea0f03882da84ad30d2df45b39122c80525911915d09b2"),
    ("ref_ivrs", "IVRS", 0, 408, "be490d6150bf883fed200cbce0e260e146340328f28ba3065b3d7d49e38f92fb"),
)
SIZES = {"DSDT": 107940, "IVRS": 408}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def extract_dump(text):
    """Parse HWiNFO-style fixed-width hexadecimal rows, ignoring ASCII column."""
    tables = {}
    name = None
    for line in text.splitlines():
        header = re.match(r"^([A-Z0-9_!]{4}) @ ", line)
        if header:
            name = header[1] if header[1] in SIZES else None
            if name:
                if name in tables:
                    raise ValueError(f"duplicate {name} table")
                tables[name] = bytearray()
            continue
        row = re.match(r"^\s*([0-9A-Fa-f]+): (.*)$", line)
        if name and row:
            data = tables[name]
            if int(row[1], 16) != len(data):
                raise ValueError(f"non-contiguous {name} hex rows")
            hexcol = row[2].split("  ", 1)[0].strip()
            if not re.fullmatch(r"[0-9A-Fa-f]{2}(?: [0-9A-Fa-f]{2}){0,15}", hexcol):
                raise ValueError(f"malformed {name} hex row")
            data.extend(bytes.fromhex(hexcol))
    if set(tables) != set(SIZES):
        raise ValueError("dump must contain one DSDT and one IVRS")
    return {name: bytes(data) for name, data in tables.items()}


def checked_ranges(tables):
    for name, size in SIZES.items():
        data = tables[name]
        if (len(data) != size or data[:4] != name.encode("ascii")
                or int.from_bytes(data[4:8], "little") != size or sum(data) % 256):
            raise ValueError(f"{name}: signature, length or checksum mismatch")
    result = []
    for name, table, offset, size, expected in SPECS:
        data = tables[table][offset:offset + size]
        if len(data) != size or digest(data) != expected:
            raise ValueError(f"{name}: SHA-256 mismatch; unsupported ACPI configuration")
        result.append((name, data))
    return result


def format_arrays(arrays):
    blocks = []
    for name, data in arrays:
        rows = [",".join(f"0x{v:02x}" for v in data[i:i+16])
                for i in range(0, len(data), 16)]
        blocks.append("static const U8 " + name + "[]={\n" + ",\n".join(rows) + "\n};")
    return "\n".join(blocks)


def render_source(template, arrays):
    if template.count(MARKER) != 1:
        raise ValueError("expected exactly one reference-data marker")
    return template.replace(MARKER, format_arrays(arrays)).encode("ascii")


def reconstruct(template, tables):
    source = render_source(template, checked_ranges(tables))
    if digest(source) != SOURCE_SHA256:
        raise ValueError("reconstructed source SHA-256 mismatch")
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--dsdt", type=Path)
    parser.add_argument("--ivrs", type=Path)
    parser.add_argument("--template", type=Path, default=Path("src/LegionNPU.c.in"))
    parser.add_argument("--output", type=Path, default=Path("build/LegionNPU.c"))
    args = parser.parse_args()
    if bool(args.dump) == bool(args.dsdt or args.ivrs) or (not args.dump and not (args.dsdt and args.ivrs)):
        parser.error("supply either --dump or both --dsdt and --ivrs")
    try:
        if args.output.resolve() in {p.resolve() for p in (args.dump, args.dsdt, args.ivrs, args.template) if p}:
            raise ValueError("output must not overwrite an input")
        args.output.unlink(missing_ok=True)
        tables = (extract_dump(args.dump.read_text(encoding="utf-8-sig"))
                  if args.dump else {"DSDT": args.dsdt.read_bytes(), "IVRS": args.ivrs.read_bytes()})
        source = reconstruct(args.template.read_text(encoding="ascii"), tables)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(source)
        print(f"PASS: five reference hashes and source SHA-256 {digest(source)}")
    except (OSError, ValueError, UnicodeError, KeyError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
