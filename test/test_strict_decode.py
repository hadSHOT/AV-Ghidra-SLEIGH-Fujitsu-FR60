import tempfile
import unittest
from pathlib import Path
from strict_decode import load, unknown_operand

class StrictDecodeTests(unittest.TestCase):
    def test_known_unknown_operands(self):
        for reg in ("BP", "FCR", "ESR", "DBR"):
            with self.subTest(reg=reg):
                self.assertTrue(unknown_operand(2, "MOV R0," + reg, 2, "mov r0,???"))
                self.assertTrue(unknown_operand(2, "LD @SP+," + reg, 2, "ld @r15+,???"))
                self.assertTrue(unknown_operand(2, "ST " + reg + ",@-SP", 2, "st ???,@-r15"))

    def test_reject_unrelated_differences(self):
        for gl, gt, ol, ot in [
            (4, "MOV R0,BP", 2, "mov r0,???"),
            (2, "MOV R1,BP", 2, "mov r0,???"),
            (2, "ADD R0,BP", 2, "mov r0,???"),
            (2, "MOV R0,R1", 2, "mov r0,???"),
            (2, "MOV R0,BP", 2, "mov r0,esr"),
        ]:
            with self.subTest(gt=gt, ot=ot):
                self.assertFalse(unknown_operand(gl, gt, ol, ot))

    def test_load(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "slots.txt"
            p.write_text("00000000 2 NOP\n00000006 0 BAD\n")
            self.assertEqual(load(p, 2), {0: (2, "NOP"), 6: (0, "BAD")})
            for bad in [
                "00000000 2 NOP\n",
                "00000000 2 NOP\n00000000 2 NOP\n",
                "00000000 2 NOP\n00000007 2 NOP\n",
                "00000000 2 NOP\n00000006 3 NOP\n",
                "00000000 2 NOP\n0000000c 2 NOP\n",
            ]:
                p.write_text(bad)
                with self.assertRaises(ValueError):
                    load(p, 2)

if __name__ == "__main__":
    unittest.main()
