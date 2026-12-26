import tempfile
import unittest
from pathlib import Path

from strict_delay_slot import validate

CASE = dict(id="DS-001", base=0x1000, hex="9f01cff1",
            expected={"PC": 0x2000, "R1": 255})
GOOD = """LANGUAGE\tfr81:BE:16:default\tfcc911
ENTRY\t00001000\ttrue\ttrue
INS\t00001000\t2\t9f01\t1\tfalse\tnull\tCOMPUTED_JUMP\tJMP:D @R1
FLOWS\t00001000\t[]
PCODE_COUNT\t00001000\t1
PCODE\t00001000\t0\tBRANCHIND R1
INS\t00001002\t2\tcff1\t0\ttrue\t00001004\tFALL_THROUGH\tLDI:8 #0xff,R1
FLOWS\t00001002\t[]
PCODE_COUNT\t00001002\t1
PCODE\t00001002\t0\tCOPY
BLOCK\t00001000\t00001000\t00001003
END
"""


class StrictDelaySlotTest(unittest.TestCase):
    def check(self, data=GOOD, case=CASE):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"evidence.tsv"
            p.write_text(data)
            return validate(case, "fr81", p)

    def test_valid_structure_not_execution(self):
        result = self.check()
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["instructions"], 2)
        self.assertEqual(result["pcode_ops"], 2)
        self.assertEqual(result["blocks"], 1)
        self.assertFalse(result["execution_verified"])

    def test_structural_errors(self):
        mutations = [
            GOOD.replace("END\n", ""),
            GOOD.replace("fr81:BE", "fr60:BE"),
            GOOD.replace("PCODE_COUNT\t00001000\t1", "PCODE_COUNT\t00001000\t2"),
            GOOD.replace("FLOWS\t00001000\t[]\n", ""),
            GOOD.replace("END\n", "ENTRY\t00001000\ttrue\ttrue\nEND\n"),
            GOOD.replace("END\n", "EDGE\t00002000\t00002000\t00001000\tJUMP\nEND\n"),
            GOOD.replace("ENTRY\t00001000", "ENTRY\t00001004"),
            GOOD.replace("PCODE\t00001002\t0", "PCODE\t00001002\t1"),
        ]
        for i, data in enumerate(mutations):
            with self.subTest(mutation=i):
                with self.assertRaises(ValueError):
                    self.check(data)

    def test_architecture_discrepancies(self):
        for old, new in [
            ("9f01\t1", "9f00\t1"),
            ("9f01\t1", "9f01\t0"),
            ("cff1\t0\ttrue", "cff1\t0\tfalse"),
            ("true\ttrue", "false\tfalse"),
        ]:
            with self.subTest(old=old, new=new):
                result = self.check(GOOD.replace(old, new))
                self.assertTrue(result["issues"])
                self.assertFalse(result["execution_verified"])

    def test_diagnostic_multiple_entries(self):
        case = dict(CASE, expected=None, entries=[0x1000, 0x1002])
        data = GOOD.replace("END\n", "ENTRY\t00001002\tfalse\ttrue\nEND\n")
        result = self.check(data, case)
        self.assertTrue(result["diagnostic"])
        self.assertFalse(result["execution_verified"])
        self.assertEqual(result["issues"], [])


if __name__ == "__main__":
    unittest.main()
