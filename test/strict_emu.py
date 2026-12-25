#!/usr/bin/env python3
"""Validate the complete upstream emulator result set."""
import argparse
import re
from pathlib import Path
from emu_tests import TESTS

def validate(data, broken=None):
    names = [t[0] for t in TESTS]
    if broken is not None and broken not in names:
        raise ValueError("unknown negative control")
    lines = data.splitlines()
    if len(lines) != len(names) + 1:
        raise ValueError("missing or extra result lines")
    for line, name in zip(lines, names):
        if name == broken:
            expected = next(t[3] for t in TESTS if t[0] == name)
            key, got = next(iter(expected.items()))
            want = got ^ 1
            if line != f"FAIL {name}: {key}={got:x} (want {want:x})":
                raise ValueError(f"unexpected negative result: {line}")
        elif line != f"PASS {name}":
            raise ValueError(f"unexpected result for {name}: {line}")
    failures = int(broken is not None)
    if lines[-1] != f"emulator tests: {len(names)-failures} passed, {failures} failed":
        raise ValueError("incorrect summary")
    return len(names)-failures, failures

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("--break", dest="broken", choices=[t[0] for t in TESTS])
    args = parser.parse_args()
    try:
        passed, failed = validate(args.result.read_text(), args.broken)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Emulator gate rejected: {exc}\n")
    print(f"Emulator gate accepted: {passed} passed, {failed} expected failures")

if __name__ == "__main__":
    main()
