import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from gen_delay_slot_cases import generate
from prepare_delay_slot_batch import prepare, select_cases

HERE = Path(__file__).resolve().parent

# Simulate only the headless process boundary; never claim Java/Ghidra validation.
FAKE_HEADLESS = """#!/usr/bin/env python3
import os
from pathlib import Path
import sys
args = sys.argv[1:]
assert args[args.index('-loader')+1] == 'BinaryLoader'
assert '-noanalysis' in args and '-deleteProject' in args
script = args.index('-postScript')
assert args[script+1:script+3] == ['DelaySlotCheck.java', 'batch']
jobs, evidence, lang = args[script+3:script+6]
assert args[args.index('-processor')+1] == lang + ':BE:16:default'
images = Path(args[args.index('-import')+1])
rows = [line.split('\t') for line in Path(jobs).read_text().splitlines()]
assert set(p.name for p in images.iterdir()) == {name for name, _ in rows}
with open(os.environ['FAKE_CALLS'], 'a') as f:
    f.write(lang + '\\n')
for name, entry_list in rows:
    case_id = name[:-4]
    if os.environ.get('FAKE_FAILURE') == 'missing' and case_id == 'DS-001' and lang == 'fr60':
        continue
    raw = (Path(evidence).parent / 'cases' / name).read_bytes()
    image = (images / name).read_bytes()
    assert image[0x1000:0x1000+len(raw)] == raw
    entries = [int(x, 16) for x in entry_list.split()]
    lines = ['LANGUAGE\\t' + lang + ':BE:16:default\\tfcc911']
    for entry in entries:
        lines.append(f'ENTRY\\t{entry:08x}\\ttrue\\ttrue')
    if case_id == 'DS-009':
        instructions = [(entry, image[entry:entry+2], 0, 'false') for entry in entries]
    else:
        instructions = [(0x1000, raw[:-2], 1, 'false'), (0x1000+len(raw)-2, raw[-2:], 0, 'true')]
    for a, code, depth, slot in instructions:
        lines += [f'INS\\t{a:08x}\\t{len(code)}\\t{code.hex()}\\t{depth}\\t{slot}\\tnull\\tFALL_THROUGH\\tFAKE',
                  f'FLOWS\\t{a:08x}\\t[]', f'PCODE_COUNT\\t{a:08x}\\t0']
    lines.append('END')
    (Path(evidence) / (case_id + '.' + lang + '.tsv')).write_text('\\n'.join(lines)+'\\n')
if lang == 'fr60':
    if os.environ.get('FAKE_FAILURE') == 'exit':
        sys.exit(7)
    if os.environ.get('FAKE_FAILURE') == 'script':
        print('SCRIPT ERROR (fake)')
    if os.environ.get('FAKE_FAILURE') == 'extra':
        (Path(evidence) / 'unexpected.tsv').write_text('END')
"""


class DelaySlotBatchTest(unittest.TestCase):
    def test_full_manifest_and_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(prepare(root, "full"), dict(fr60=266, fr81=331))
            cases = generate()
            manifest = json.loads((root / "cases/manifest.json").read_text())
            self.assertEqual(manifest, dict(schema=1, cases=cases))
            self.assertEqual(len((root / "jobs.tsv").read_text().splitlines()), 597)
            for lang in ("fr60", "fr81"):
                expected = {c["id"] + ".bin": c for c in cases if lang in c["languages"]}
                images = root / "images" / lang
                self.assertEqual({p.name for p in images.iterdir()}, set(expected))
                for line in (root / f"jobs-{lang}.tsv").read_text().splitlines():
                    name, entries = line.split("\t")
                    case = expected.pop(name)
                    image = (images / name).read_bytes()
                    raw = bytes.fromhex(case["hex"])
                    self.assertEqual(image, bytes(case["base"]) + raw +
                                     bytes(0x2002 - case["base"] - len(raw)))
                    self.assertEqual(entries, " ".join(hex(x) for x in
                                     case.get("entries", [case["base"]])))
                self.assertFalse(expected)

    def test_smoke_exact_subset(self):
        smoke = select_cases("smoke")
        expected = [c for c in generate() if not c["id"].startswith(("DS-006-", "DS-008-"))]
        self.assertTrue(all(c in smoke for c in expected))
        self.assertEqual(len(smoke), 15)
        self.assertEqual(sum(len(c["languages"]) for c in smoke), 27)
        self.assertTrue(all(c in generate() for c in smoke))
        with self.assertRaises(ValueError):
            select_cases("invalid")

    def run_fake(self, mode, failure=""):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            support = root / "ghidra/support"
            support.mkdir(parents=True)
            headless = support / "analyzeHeadless"
            headless.write_text(FAKE_HEADLESS)
            headless.chmod(0o755)
            calls = root / "calls"
            output = root / "output"
            env = dict(os.environ, GHIDRA_INSTALL_DIR=str(support.parent),
                       FAKE_CALLS=str(calls), FAKE_FAILURE=failure)
            result = subprocess.run(["bash", str(HERE / "reproduce-delay-slot.sh"),
                                     str(output), mode], env=env, capture_output=True,
                                    text=True, timeout=30)
            self.assertEqual(calls.read_text().splitlines(), ["fr60", "fr81"],
                             result.stdout + result.stderr)
            report = json.loads((output / "report.json").read_text())
            self.assertTrue(all(not r.get("execution_verified")
                                for r in report["reports"]))
            self.assertEqual(len(report["reports"]), 597 if mode == "full" else 27)
            self.assertEqual(result.returncode, int(bool(failure)), result.stdout + result.stderr)
            if failure == "missing":
                self.assertEqual(sum("structural_error" in r for r in report["reports"]), 1)
            elif failure == "extra":
                self.assertEqual(report["unexpected_files"], ["unexpected.tsv"])
            elif not failure:
                self.assertTrue(all(not r.get("issues") and not r.get("structural_error")
                                    for r in report["reports"]))
            self.assertEqual(len((output / "batch-runs.tsv").read_text().splitlines()), 3)
            # Refuse stale output; a repeat must not launch another JVM.
            again = subprocess.run(["bash", str(HERE / "reproduce-delay-slot.sh"),
                                    str(output), mode], env=env, capture_output=True)
            self.assertNotEqual(again.returncode, 0)
            self.assertEqual(calls.read_text().splitlines(), ["fr60", "fr81"])

    def test_full_two_launches(self):
        self.run_fake("full")

    def test_smoke_two_launches(self):
        self.run_fake("smoke")

    def test_failure_is_not_waived(self):
        for failure in ("missing", "extra", "script", "exit"):
            with self.subTest(failure=failure):
                self.run_fake("smoke", failure)


if __name__ == "__main__":
    unittest.main()
