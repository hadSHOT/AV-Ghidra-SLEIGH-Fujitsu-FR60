import unittest
from golden_decode import compare, digest

class GoldenTests(unittest.TestCase):
    def test_exact_and_mutations(self):
        original = (b"00000000 2 FADDs FR1,FR2\n"
                    b"00000006 2 FSUBs FR1,FR2\n"
                    b"0000000c 2 FDIVs FR1,FR2\n"
                    b"00000012 4 FLDM (FR0)\n"
                    b"00000018 2 ADD R1,R2\n")
        sha = digest(original)
        self.assertTrue(compare(original,5,sha))
        for changed in (
            original.replace(b"FADDs",b"TEMP").replace(b"FSUBs",b"FADDs").replace(b"TEMP",b"FSUBs"),
            original.replace(b"FDIVs FR1,FR2",b"FDIVs FR2,FR1"),
            original.replace(b"4 FLDM",b"2 FLDM"),
            original.replace(b"FLDM (FR0)",b"FLDM (FR1)"),
            original.replace(b"ADD R1,R2",b"ADD R2,R1"),
            original.replace(b"2 ADD R1,R2",b"0 BAD"),
        ):
            with self.subTest(changed=changed):
                self.assertFalse(compare(changed,5,sha))
        for changed in (b"\n".join(original.splitlines()[:-1])+b"\n",
                        original.replace(b"00000006",b"00000000"),
                        original.replace(b"00000006",b"00000007")):
            with self.assertRaises(ValueError):
                compare(changed,5,sha)

if __name__ == "__main__":
    unittest.main()
