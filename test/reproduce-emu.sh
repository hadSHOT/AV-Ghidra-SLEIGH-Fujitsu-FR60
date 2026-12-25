#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
W=$(realpath -m "${1:?output directory}")
TOOLS=$(realpath "${2:?GNU build directory}")
mkdir -p "$W"
rm -rf "$W/tools"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
ln -sf "$TOOLS/gas/as-new" "$tmp/fr30-elf-as"
ln -sf "$TOOLS/binutils/objcopy" "$tmp/fr30-elf-objcopy"
ln -sf "$TOOLS/binutils/nm-new" "$tmp/fr30-elf-nm"
export FR30_TOOL_PREFIX="$tmp/fr30-elf-"
for tool in as objcopy nm; do
    "${FR30_TOOL_PREFIX}$tool" --version
done | tee "$W/toolchain-versions.txt"
python3 "$HERE/emu_tests.py" "$W/positive"
python3 "$HERE/emu_tests.py" "$W/negative" --break add
cmp "$W/positive/emu.bin" "$W/negative/emu.bin"
for lang in fr81 fr60; do
    for mode in positive negative; do
        result="$W/$lang-$mode.txt"
        rm -f "$result"
        timeout 180 bash "$HERE/ghidra-script.sh" raw "$lang:BE:16:default" "$W/$mode/emu.bin" EmuCheck.java "$W/$mode/emu.txt" "$result"
        cat "$result"
        if [[ $mode == negative ]]; then
            if python3 "$HERE/strict_emu.py" "$result"; then
                echo "Negative control incorrectly accepted" >&2
                exit 1
            fi
            python3 "$HERE/strict_emu.py" "$result" --break add
        else
            python3 "$HERE/strict_emu.py" "$result"
        fi
    done
done

test ! -e "$W/tools"
