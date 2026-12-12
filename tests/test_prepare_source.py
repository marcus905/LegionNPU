import importlib.util
from pathlib import Path
import tempfile
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("prepare_source", ROOT / "tools/prepare_source.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

class GeneratorTests(unittest.TestCase):
    def test_format(self):
        self.assertEqual(gen.format_arrays([("a", bytes([1, 2]))]), "static const U8 a[]={\n0x01,0x02\n};")

    def test_dump(self):
        dump = "DSDT @ 0x1\n    0000: 44 53 44 54  DSDT\nIVRS @ 0x2\n    0000: 49 56 52 53  IVRS\n"
        self.assertEqual(gen.extract_dump(dump), {"DSDT": b"DSDT", "IVRS": b"IVRS"})
        with self.assertRaises(ValueError):
            gen.extract_dump(dump.replace("0000: 49", "0001: 49"))
        with self.assertRaises(ValueError):
            gen.extract_dump(dump + dump)

    def test_hash_rejection(self):
        tables = {}
        for name, size in gen.SIZES.items():
            b = bytearray(size)
            b[:4] = name.encode("ascii")
            b[4:8] = size.to_bytes(4, "little")
            b[9] = (-sum(b)) & 255
            tables[name] = bytes(b)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            gen.checked_ranges(tables)

    def test_template(self):
        template = (ROOT / "src/LegionNPU.c.in").read_text(encoding="ascii")
        self.assertEqual(template.count(gen.MARKER), 1)
        for name, *_ in gen.SPECS:
            self.assertNotIn("static const U8 " + name + "[]", template)
        with self.assertRaises(ValueError):
            gen.render_source("missing marker", [])

    def test_syntax_only(self):
        template = (ROOT / "src/LegionNPU.c.in").read_text(encoding="ascii")
        arrays = [(name, bytes(size)) for name, _, _, size, _ in gen.SPECS]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "syntax.c"
            path.write_bytes(gen.render_source(template, arrays))
            subprocess.run(["clang", "--target=x86_64-pc-windows-msvc", "-ffreestanding", "-fshort-wchar", "-fno-stack-protector", "-mno-red-zone", "-O2", "-Wall", "-Wextra", "-Werror", "-fsyntax-only", str(path)], check=True)
