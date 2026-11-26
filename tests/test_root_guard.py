# SPDX-License-Identifier: GPL-2.0-only
import pathlib
import subprocess
import unittest

MODULE = pathlib.Path(__file__).resolve().parents[1] / 'initramfs' / 'pine-root-guard.sh'
UUID = '12345678-1234-5678-9abc-123456789abc'

def call(function, *args):
    return subprocess.run(['sh', '-c', '. "$1"; shift; "$@"', 'test', str(MODULE), function, *args], capture_output=True, text=True)

class RootGuardTests(unittest.TestCase):
    def test_uuid_among_android_boot_arguments(self):
        r = call('pine_root_uuid', 'root=/dev/dm-0 pine.root=UUID='+UUID+' androidboot.mode=charger')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, UUID)

    def test_missing_duplicate_or_arbitrary_device_is_rejected(self):
        for cmdline in ('root=/dev/mmcblk0p60', 'pine.root=/dev/mmcblk0p60', 'pine.root=UUID='+UUID+' pine.root=UUID='+UUID):
            with self.subTest(cmdline=cmdline):
                self.assertNotEqual(call('pine_root_uuid', cmdline).returncode, 0)

    def test_malformed_uuid_is_rejected(self):
        for value in ('-'*36, '12345678123456789abc123456789abc', UUID+'x', '$(touch /tmp/pine-unsafe)'):
            with self.subTest(value=value):
                self.assertNotEqual(call('pine_root_uuid', 'pine.root=UUID='+value).returncode, 0)

    def test_only_matching_external_sd_is_accepted(self):
        r=call('pine_root_matches','/dev/mmcblk1p1','SD',UUID,UUID.replace('-',''))
        self.assertEqual(r.returncode,0,r.stderr)

    def test_internal_mmc_is_rejected_even_with_same_uuid(self):
        self.assertNotEqual(call('pine_root_matches','/dev/mmcblk0p1','MMC',UUID,UUID.replace('-','')).returncode,0)

    def test_wrong_card_or_uuid_is_rejected(self):
        for device,kind,actual in (('/dev/mmcblk1p2','SD',UUID.replace('-','')),('/dev/mmcblk1p1','MMC',UUID.replace('-','')),('/dev/mmcblk1p1','SD','0'*32)):
            self.assertNotEqual(call('pine_root_matches',device,kind,UUID,actual).returncode,0)

if __name__=='__main__': unittest.main()
