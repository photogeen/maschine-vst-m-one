#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 params.py
python3 adapt.py
dest="SD/Native Instruments/VST/M-ONE.vst3/Contents"
mkdir -p "$dest/x86_64-linux" "$dest/Resources/ROMs" "$dest/Resources/Banks/Fullban"
cp upstream/Preview.m1b "$dest/Resources/Banks/Fullban/"
mkdir -p target/engine
for f in bridge.cpp upstream/m1_romload.cpp upstream/m1/src/*.cpp;do
 ./zigcc -std=gnu++17 -fno-exceptions -fno-rtti -Iupstream -Iupstream/m1/include -O3 -fPIC -fvisibility=hidden -fwrapv -c "$f" -o "target/engine/$(basename "$f").o"
done
zig ar rcs target/engine/libmone.a target/engine/*.cpp.o
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$PWD/zigcc"
cargo build --locked --release --target x86_64-unknown-linux-gnu --lib --example probe
cp target/x86_64-unknown-linux-gnu/release/libmone.so "$dest/x86_64-linux/M-ONE.so"
