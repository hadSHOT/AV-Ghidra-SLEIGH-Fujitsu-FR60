import contextlib
import io
import json
import tempfile
import struct
import unittest
from pathlib import Path
from unittest.mock import patch
import constructor_coverage as coverage

class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def test_fldm_binary(self):
        data = b"".join(struct.pack(">HHH", op, mask, 0)
                        for op in range(0x07dc,0x07e0) for mask in range(4))
        coverage.validate_fldm_binary(data, masks=4)
        for offset in (0, 2, 4, 6):
            bad = bytearray(data)
            bad[offset+1] ^= 1
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                coverage.validate_fldm_binary(bad, masks=4)
        for bad in (data[:-6], data[6:12]+data[:6]+data[12:], data+data[:6]):
            with self.assertRaises(ValueError):
                coverage.validate_fldm_binary(bad, masks=4)

    def test_constructor_identity(self):
        missing = [dict(table="CC",id=0)] + [dict(table="instruction",id=i) for i in (1,6,13,47,51,55)]
        added = [dict(table=t,id=0) for t in ("fldm_fr13","fldm_fr5","fldm_fr3")]
        self.assertTrue(coverage.identity_matches("fr81",missing,added))
        self.assertTrue(coverage.identity_matches("fr60",missing,[]))
        self.assertFalse(coverage.identity_matches("fr81",missing[:-1]+[dict(table="instruction",id=56)],added))
        self.assertFalse(coverage.identity_matches("fr81",missing,added[:-1]+[dict(table="fldm_fr4",id=0)]))
        self.assertFalse(coverage.identity_matches("fr81",missing+[missing[0]],added))
        self.assertFalse(coverage.identity_matches("fr60",missing,added))

    def test_registry_validation(self):
        p = self.directory / "registry.tsv"
        header = "table\tid\tsource\tline\thits\tfirst_offset\n"
        valid = "instruction\t0\ta.sinc\t1\t1\t0\n"
        p.write_text(header + valid + "operand\t0\ta.sinc\t2\t0\t-\n")
        self.assertEqual(len(coverage.load(p, 2, full=True)), 2)
        for bad in (valid + valid, valid.replace("\t1\t0\n", "\t1\t1\n"),
                    valid.replace("\t1\t0\n", "\t0\t0\n"),
                    valid.replace("\t1\t0\n", "\t3\t0\n"), ""):
            with self.subTest(bad=bad):
                p.write_text(header + bad)
                with self.assertRaises(ValueError):
                    coverage.load(p, 2, full=True)

    def fixture(self, corpus, operand_hits=0, line=2, root_hits=1):
        stem = self.directory / ("fr60-" + corpus)
        root = f"0\ta.sinc\t1\t{root_hits}\t0\n"
        operand = f"operand\t0\ta.sinc\t{line}\t{operand_hits}\t" + ("0" if operand_hits else "-") + "\n"
        Path(str(stem)+".txt.constructors.tsv").write_text("id\tsource\tline\thits\tfirst_offset\n"+root)
        Path(str(stem)+".txt.all-constructors.tsv").write_text("table\tid\tsource\tline\thits\tfirst_offset\ninstruction\t"+root+operand)
        stem.with_suffix(".json").write_text(json.dumps({"counts":{"both_decode":1}}))

    def test_accounting_and_registry(self):
        self.fixture("first")
        self.fixture("fuzz", line=3)
        with self.assertRaisesRegex(ValueError, "registries differ"):
            coverage.report(self.directory, "fr60")
        self.fixture("fuzz", root_hits=2)
        with self.assertRaisesRegex(ValueError, "do not account"):
            coverage.report(self.directory, "fr60")

    def test_baseline_mismatch_is_failure(self):
        self.fixture("first")
        self.fixture("fuzz", operand_hits=1)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(coverage.report(self.directory, "fr60"))
        result = json.loads((self.directory/"fr60-coverage.json").read_text())
        self.assertEqual(result["reached"], 2)
        self.assertFalse(result["baseline_matched"])

if __name__ == "__main__":
    unittest.main()
