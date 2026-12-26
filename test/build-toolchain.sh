#!/usr/bin/env bash
set -euo pipefail
W=$(realpath -m "${1:?work directory}")
P=$(realpath -m "${2:?install prefix}")
J=${JOBS:-2}
mkdir -p "$W/downloads" "$P"
cd "$W/downloads"
fetch() {
    local url=$1 hash=$2 file=${1##*/}
    if ! printf '%s  %s\n' "$hash" "$file" | sha256sum -c -; then
        rm -f "$file" "$file.part"
        curl -fL --retry 3 --connect-timeout 20 --max-time 600 "$url" -o "$file.part"
        printf '%s  %s\n' "$hash" "$file.part" | sha256sum -c -
        mv "$file.part" "$file"
    fi
}
fetch https://ftp.gnu.org/gnu/binutils/binutils-2.45.tar.xz c50c0e7f9cb188980e2cc97e4537626b1672441815587f1eab69d2a1bfbef5d2
fetch https://gcc.gnu.org/pub/gcc/releases/gcc-14.3.0/gcc-14.3.0.tar.gz ace8b8b0dbfe6abfc22f821cb093e195aa5498b7ccf7cd23e4424b9f14afed22
fetch https://sourceware.org/pub/newlib/newlib-4.5.0.20241231.tar.gz 33f12605e0054965996c25c1382b3e463b0af91799001f5bb8c0630f2ec8c852
sha256sum *.tar.* > "$W/source-sha256.txt"
cd "$W"
for src in binutils-2.45 gcc-14.3.0 newlib-4.5.0.20241231; do
    rm -rf "$src" "build-$src"
    tar xf downloads/"$src".tar.*
    mkdir "build-$src"
done
export PATH="$P/bin:$PATH"
cd "$W/build-binutils-2.45"
../binutils-2.45/configure --target=fr30-elf --prefix="$P" --disable-nls --disable-werror --disable-gdb --disable-sim --disable-gprofng --without-zstd --without-debuginfod
make -j"$J"
make install
cd "$W/build-gcc-14.3.0"
../gcc-14.3.0/configure --target=fr30-elf --prefix="$P" --enable-languages=c --with-newlib --without-headers --disable-nls --disable-shared --disable-threads --disable-libssp --disable-libquadmath --disable-libatomic --disable-multilib --without-isl
make -j"$J" all-gcc
make install-gcc
cd "$W/build-newlib-4.5.0.20241231"
../newlib-4.5.0.20241231/configure --target=fr30-elf --prefix="$P" --disable-multilib
make -j"$J"
make install
cd "$W/build-gcc-14.3.0"
make -j"$J" all-target-libgcc
make install-target-libgcc
fr30-elf-gcc --version
fr30-elf-as --version
