import tempfile
import unittest
from pathlib import Path
from differential_real import listing, manifest, failure_details, compare, NAMES, VERSIONS


class DifferentialRealTests(unittest.TestCase):
    def test_failure_details(self):
        text = """==== foo @ 00001000  (void foo())
DECOMPILE FAILED: Low-level Error: Bad instruction count exceeded:
    Instruction at (ram,0x00001004) overlaps instruction at (ram,0x00001002)
==== bar @ 00002000  (void bar())
DECOMPILE FAILED: 
Low-level Error: Overlapping input varnodes
==== good @ 00003000  (void good())
void good() {}
"""
        errors = failure_details(text)
        self.assertEqual(len(errors), 2)
        self.assertEqual(errors[0]["function"], "foo")
        self.assertEqual(errors[0]["category"], "bad_instruction_count")
        self.assertEqual(errors[0]["overlaps"], [("00001004", "00001002")])
        self.assertEqual(errors[1]["category"], "overlapping_input_varnodes")

    def test_listing_rejects_invalid_rows(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "listing"
            for rows in ("", "1001 9f00 JMP:D @R0", "1000 00 NOP",
                         "1000 9f00 JMP:D @R0\n1000 9f00 JMP:D @R0"):
                with self.subTest(rows=rows):
                    p.write_text(rows)
                    with self.assertRaises(ValueError):
                        listing(p)

    def test_compare_and_negative_controls(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            names = (*NAMES, "zlib_inflate.o", "zlib_deflate.o")
            for version in VERSIONS:
                folder = root / version
                (folder / "analysis").mkdir(parents=True)
                (folder / "sample-sha256.txt").write_text(
                    "".join("a"*64 + "  " + name + "\n" for name in names))
                for name in NAMES:
                    p = folder / "analysis" / name
                    for ext, data in {".img": "image", ".lst": "1000 9f00 JMP:D @R0\n",
                                      ".sum": "instructions: 1\ndecompile: 1 ok, 0 failed, 0 timed out\n",
                                      ".c": "==== good @ 00001000  (void good())\nvoid good() {}\n"}.items():
                        Path(str(p)+ext).write_text(data)
            p = root / "12.2" / "analysis" / NAMES[0]
            lst = Path(str(p)+".lst")
            lst.write_text("1002 9f00 JMP:D @R0\n")
            result = compare(root)["12.2"][NAMES[0]]
            self.assertEqual(set(result["removed"]), {"00001000"})
            self.assertEqual(set(result["added"]), {"00001002"})
            for path, replacement in (
                (Path(str(p)+".img"), "different"),
                (Path(str(p)+".sum"), "instructions: 2\ndecompile: 1 ok, 0 failed, 0 timed out\n"),
                (Path(str(p)+".c"), "==== bad @ 00001000  (void bad())\nDECOMPILE FAILED: unknown\n"),
                (root / "12.2" / "sample-sha256.txt", "invalid")):
                with self.subTest(path=path):
                    original = path.read_bytes()
                    path.write_text(replacement)
                    with self.assertRaises(ValueError):
                        compare(root)
                    path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
