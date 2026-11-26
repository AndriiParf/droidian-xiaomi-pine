#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Run against the patched #9 source with Android clang r450784d on PATH.
set -euo pipefail
if [[ $# != 2 ]]; then
    echo "Usage: $0 PATCHED_KERNEL_SOURCE OUTPUT_DIR" >&2
    exit 2
fi
repo=$(cd -- "$(dirname -- "$0")/.." && pwd)
source_tree=$(realpath -- "$1")
mkdir -p -- "$2"
out=$(realpath -- "$2")
export KBUILD_BUILD_USER=pine-port KBUILD_BUILD_HOST=builder
export KBUILD_BUILD_VERSION=9 KCONFIG_NOTIMESTAMP=1
cp "$repo/kernel/kernel.config" "$out/.config"
args=( -C "$source_tree" "O=$out" ARCH=arm64 LLVM=1 LLVM_IAS=1
       CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_ARM32=arm-linux-gnueabi- )
make "${args[@]}" olddefconfig
make "${args[@]}" -j"${JOBS:-$(nproc)}" Image.gz dtbs

dt="$out/arch/arm64/boot/dts/xiaomi-sdm439"
merged="$out/pine-merged.dtb"
fdtoverlay -i "$dt/sdm439-pine.dtb" -o "$merged" "$dt/sdm439-qrd-overlay-pine.dtbo"
fdtput -t x "$merged" / qcom,board-id b 2
fdtput -t x "$merged" / qcom,msm-id 10161 0
cat "$out/arch/arm64/boot/Image.gz" "$merged" > "$out/pine-Image.gz-dtb"
sha256sum "$out/pine-Image.gz-dtb"
