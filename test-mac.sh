#!/bin/sh
set -eu
python3 adapt.py
python3 params.py
mkdir -p target/mac/bin
ln -sfn "$PWD/SD/Native Instruments/VST/M-ONE.vst3/Contents/Resources" target/mac/Resources
for f in bridge.cpp upstream/m1_romload.cpp upstream/m1/src/*.cpp;do
 clang++ -std=c++17 -Iupstream -Iupstream/m1/include -O2 -fPIC -fwrapv ${TESTFLAGS:-} -c "$f" -o "target/mac/$(basename "$f").o"
done
ar rcs target/mac/libmone.a target/mac/*.cpp.o
cargo build --locked --release --example probe --lib
cp target/release/libmone.dylib target/mac/bin/
target/release/examples/probe ./target/mac/bin/libmone.dylib "$@"
