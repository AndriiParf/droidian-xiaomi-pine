#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Pack a Pine kernel and a standalone BusyBox initramfs for an external ext4 SD root."""
import argparse
import gzip
import hashlib
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPLETS = ('sh', 'cat', 'dd', 'ip', 'ln', 'mkdir', 'mount', 'od', 'printf', 'sleep', 'tr', 'umount')
BASE_ARGS = (
    'enforcing=0 console=tty0 panic=20 androidboot.hardware=qcom '
    'msm_rtb.filter=0x237 ehci-hcd.park=3 lpm_levels.sleep_disabled=1 '
    'androidboot.bootdevice=7824900.sdhci androidboot.usbconfigfs=true loop.max_part=7 '
    'console=ttyMSM0,115200,n8 androidboot.console=ttyMSM0 earlycon=msm_hsl_uart,0x78B0000 '
    'firmware_class.path=/usr/lib/firmware'
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel', type=Path, required=True)
    parser.add_argument('--busybox', type=Path, required=True, help='static AArch64 BusyBox executable')
    parser.add_argument('--root-uuid', required=True, help='UUID of the ext4 filesystem, not PARTUUID')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    uuid = args.root_uuid.lower()
    if not re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', uuid):
        parser.error('expected an ext4 filesystem UUID')
    if not args.kernel.is_file() or not args.busybox.is_file():
        parser.error('kernel and BusyBox must be existing regular files')
    if args.output.exists() or args.output.is_symlink():
        parser.error('choose a new regular output file')
    try:
        with gzip.open(args.kernel, 'rb') as kernel:
            header = kernel.read(64)
    except (OSError, EOFError):
        parser.error('kernel must start with a gzip-compressed ARM64 Image')
    if header[56:60] != b'ARM\x64':
        parser.error('kernel must start with a gzip-compressed ARM64 Image')
    elf = args.busybox.read_bytes()[:20]
    if elf[:6] != b'\x7fELF\x02\x01' or elf[18:20] != b'\xb7\x00':
        parser.error('BusyBox must be a little-endian AArch64 ELF')
    programs = subprocess.check_output(['readelf', '-lW', args.busybox], text=True)
    if re.search(r'^\s*(INTERP|DYNAMIC)\s', programs, re.MULTILINE):
        parser.error('BusyBox must be statically linked')

    with tempfile.TemporaryDirectory(prefix='.pine-boot-', dir=args.output.resolve().parent) as temporary:
        work = Path(temporary)
        ramdisk = work / 'root'
        bin_dir = ramdisk / 'pinebin'
        bin_dir.mkdir(parents=True)
        shutil.copyfile(args.busybox, bin_dir / 'busybox')
        (bin_dir / 'busybox').chmod(0o755)
        for applet in APPLETS:
            (bin_dir / applet).symlink_to('busybox')
        shutil.copyfile(ROOT / 'initramfs/pine-linux-init', ramdisk / 'init')
        (ramdisk / 'init').chmod(0o755)
        shutil.copyfile(ROOT / 'initramfs/pine-root-guard.sh', ramdisk / 'pine-root-guard.sh')
        paths = ['.', *(str(path.relative_to(ramdisk)) for path in sorted(ramdisk.rglob('*')))]
        with (work / 'ramdisk.cpio').open('wb') as archive:
            subprocess.run(['cpio', '-o', '-H', 'newc', '--owner=0:0', '--reproducible', '--quiet'],
                           cwd=ramdisk, input=('\n'.join(paths) + '\n').encode(),
                           stdout=archive, check=True)
        subprocess.run(['xz', '--format=lzma', work / 'ramdisk.cpio'], check=True)
        staged = work / 'boot.img'
        subprocess.run([
            'mkbootimg', '--header_version', '1', '--pagesize', '2048',
            '--base', '0x80000000', '--kernel_offset', '0x8000',
            '--ramdisk_offset', '0x01000000', '--tags_offset', '0x100',
            '--os_version', '10.0.0', '--os_patch_level', '2021-07',
            '--cmdline', f'pine.root=UUID={uuid} {BASE_ARGS}', '--kernel', str(args.kernel),
            '--ramdisk', str(work / 'ramdisk.cpio.lzma'), '--output', str(staged),
        ], check=True)
        if not 0 < staged.stat().st_size < 67108864:
            parser.error('boot image is empty or does not fit the 64 MiB boot partition')
        digest = hashlib.sha256(staged.read_bytes()).hexdigest()
        # Publish the complete image atomically and fail if a destination appeared.
        args.output.hardlink_to(staged)
        print(f'{digest}  {args.output}')


if __name__ == '__main__':
    main()
