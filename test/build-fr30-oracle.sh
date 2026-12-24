#!/usr/bin/env bash
# Build the GNU FR30 reference decoder; require an independently verified archive digest.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ARCHIVE=$(realpath "${1:?binutils-2.45.tar.xz}")
: "${BINUTILS_SHA256:?set verified SHA-256 of GNU binutils 2.45 archive}"
[[ "$BINUTILS_SHA256" =~ ^[0-9a-fA-F]{64}$ ]]
printf '%s  %s\n' "$BINUTILS_SHA256" "$ARCHIVE" | sha256sum -c -
mkdir -p "${2:?build directory}"
W=$(cd "$2" && pwd)
tar -xf "$ARCHIVE" -C "$W"
SRC="$W/binutils-2.45"
test -x "$SRC/configure"
mkdir -p "$W/build"
cd "$W/build"
"$SRC/configure" --target=fr30-elf --disable-nls --disable-werror --disable-gdb --disable-sim --disable-gprof --disable-gprofng --disable-gold --disable-shared --enable-static --without-zstd --without-debuginfod
make -j"${JOBS:-2}" all-binutils all-gas
cc -O2 -include "$W/build/bfd/config.h" -I"$W/build/bfd" -I"$SRC/bfd" -I"$SRC/include" -I"$W/build" \
    "$HERE/slotdis.c" -o "$W/slotdis" \
    "$W/build/opcodes/.libs/libopcodes.a" "$W/build/bfd/.libs/libbfd.a" \
    "$W/build/libsframe/.libs/libsframe.a" "$W/build/libiberty/libiberty.a" -lz -ldl
"$W/build/binutils/objdump" --version
printf 'Oracle: %s\n' "$W/slotdis"
