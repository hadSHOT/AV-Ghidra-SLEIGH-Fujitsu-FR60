import unittest
from strict_emu import validate
from emu_tests import TESTS

class EmulatorGateTests(unittest.TestCase):
    def setUp(self):
        self.rows = ["PASS " + t[0] for t in TESTS] + ["emulator tests: 9 passed, 0 failed"]

    def test_positive(self):
        self.assertEqual(validate("\n".join(self.rows)), (9, 0))

    def test_negative(self):
        rows = self.rows.copy()
        rows[0] = "FAIL add: R0=c (want d)"
        rows[-1] = "emulator tests: 8 passed, 1 failed"
        self.assertEqual(validate("\n".join(rows), "add"), (8, 1))
        with self.assertRaises(ValueError):
            validate("\n".join(rows))
        rows[0] = "FAIL add: did not reach stop"
        with self.assertRaises(ValueError):
            validate("\n".join(rows), "add")

    def test_invalid_results(self):
        for rows in [self.rows[:-1], self.rows + ["extra"], [self.rows[1]] + self.rows[1:], self.rows[::-1], self.rows[:-1] + ["emulator tests: 8 passed, 1 failed"]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                validate("\n".join(rows))
        with self.assertRaises(ValueError):
            validate("\n".join(self.rows), "unknown")
