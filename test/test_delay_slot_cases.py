import json
import tempfile
import unittest
from pathlib import Path

from gen_delay_slot_cases import generate, write_cases, SOURCE


class DelaySlotCasesTest(unittest.TestCase):
    def test_coverage(self):
        cases = generate()
        self.assertEqual(len(cases), 331)
        self.assertEqual(len({c["id"] for c in cases}), 331)
        self.assertEqual(sum("fr60" in c["languages"] for c in cases), 266)
        self.assertEqual(sum("fr81" in c["languages"] for c in cases), 331)
        by_id = {c["id"]: c for c in cases}
        for cc in range(16):
            for flags in range(16):
                case = by_id[f"DS-006-{cc:X}-{flags:X}"]
                self.assertEqual(case["hex"], f"{0xf003 + 256*cc:04x}c012")
                self.assertEqual(case["expected"]["R2"], 1)
                # Independent truth table: bit index is NZVC.
                masks = (0xffff, 0, 0xf0f0, 0x0f0f, 0xaaaa, 0x5555,
                         0xff00, 0x00ff, 0xcccc, 0x3333, 0x33cc, 0xcc33,
                         0xf3fc, 0x0c03, 0xfafa, 0x0505)
                self.assertEqual(case["expected"]["PC"],
                                 0x1008 if masks[cc] & (1 << flags) else 0x1004)
            for fcc in (1, 2, 4, 8):
                case = by_id[f"DS-008-{cc:X}-{fcc:X}"]
                self.assertEqual(case["languages"], ["fr81"])
                self.assertEqual(case["hex"], f"{0x17f0 + cc:04x}0003c012")
                self.assertEqual(case["initial"]["FCR"], fcc << 28)
                self.assertEqual(case["expected"]["PC"],
                                 0x100a if cc & fcc else 0x1006)
                self.assertEqual(case["expected"]["R2"], 1)

    def test_binary_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/"a", Path(tmp)/"b"
            cases = write_cases(a)
            write_cases(b)
            expected = {c["id"] + ".bin" for c in cases} | {"manifest.json"}
            self.assertEqual({p.name for p in a.iterdir()}, expected)
            self.assertEqual({p.name for p in b.iterdir()}, expected)
            for name in expected:
                self.assertEqual((a/name).read_bytes(), (b/name).read_bytes())
            manifest = json.loads((a/"manifest.json").read_text())
            self.assertEqual(manifest, {"schema": 1, "cases": cases})
            for case in cases:
                self.assertEqual((a/(case["id"]+".bin")).read_bytes(),
                                 bytes.fromhex(case["hex"]))

    def test_invalid_fixtures(self):
        for field, value in (("id", "../bad"), ("hex", "ff"),
                             ("base", 4097), ("languages", ["fr99"]),
                             ("languages", ["fr81", "fr81"])):
            with self.subTest(field=field, value=value):
                data = json.loads(SOURCE.read_text())
                data["cases"][0][field] = value
                with tempfile.TemporaryDirectory() as tmp:
                    p = Path(tmp)/"cases.json"
                    p.write_text(json.dumps(data))
                    with self.assertRaises(ValueError):
                        generate(p)


if __name__ == "__main__":
    unittest.main()
