#!/usr/bin/env python3
"""Exhaust all second words for the existing FLDM opcode family."""
import argparse
import struct
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("wb") as stream:
        for opcode in range(0x07dc, 0x07e0):
            for mask in range(65536):
                stream.write(struct.pack(">HHH", opcode, mask, 0))

if __name__ == "__main__":
    main()
