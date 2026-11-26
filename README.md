# Droidian for Xiaomi Redmi 7A (pine)

English · [Українська](README.uk.md)

An unofficial, experimental port for the **Xiaomi Redmi 7A** (**pine**, Snapdragon 439). Debian-based Droidian arm64 boots from a microSD card with `systemd`, using a downstream Linux 4.19 kernel from LineageOS and Xiaomi's stock bootloader. The primary use case is a headless Linux system.

This repository contains kernel patches and configuration, initramfs source, system configuration, and a [build and first-boot guide](docs/BUILD.md). The build uses the upstream Droidian root filesystem and components from your own stock firmware. The boot image is built locally for your card's filesystem UUID.

## Use of AI

AI agents were used throughout development of this port, from initial research to publication. They helped design the port, authored patches and scripts, debugged failures, ran builds and checks, and wrote the documentation. The device owner set the goals, performed hands-on steps on the phone, and reported hardware test results. Droidian, Linux, LineageOS, and other upstream components retain their original authorship.

## Port status

The results below come from one Redmi 7A with an unlocked bootloader, previously running **MIUI V12.5.3.0.QCMEUXM (Android 10)**. The tested kernel was **build #9, 4.19.325-cip135-st19**. The public initramfs has a separate failure path and still needs an on-device RAM boot test.

| Subsystem | Status |
| --- | --- |
| Boot | Working. A RAM boot, booting from the stock boot partition, and an ext4 root filesystem on microSD were all verified. |
| microSD and userspace | Working. Read/write tests with SHA-256 verification, SQLite, and a two-thread workload passed. |
| Wi-Fi | Working with vendor firmware and device-specific calibration. DHCP, DNS, SSH, and reconnecting after toggling the radio were verified. |
| USB | USB networking and SSH were verified. The cable occasionally needs to be reconnected to establish a data link. |
| Charging and battery | Charging from a USB port and a wall adapter was verified, along with current and temperature readings. The tested configuration used a separate stock QG process for battery-level reporting. A full 0–100% cycle, reporting accuracy across the full range, and thermal limits remain untested. |
| Boot when power returns | Verified after shutting down and reconnecting USB to a PC. Automatic boot from a wall adapter remains unverified. |
| Display and buttons | The physical framebuffer and power and volume buttons worked. Phosh displayed an interface in an experimental software-rendered session. GPU acceleration and suitability for daily graphical use remain unverified. |
| IPv6 | Known issue in build #9: `ip -6 route show default` can loop indefinitely. `kernel/ipv6-route-dump.patch` was compiled separately as build #10 and still needs hardware testing. |
| Other hardware | Calls, SMS, mobile data, Bluetooth, audio, camera, GPS, OTG, touchscreen stability across hardware revisions, and suspend remain untested. |

## Before installation

Back up your data and keep a verified stock `boot.img` for the exact MIUI version installed on your phone. Do your first test with `fastboot boot` to load the image into RAM. The 4.19 kernel and permissive SELinux have security implications. Use a trusted network and SSH key authentication.

## Disclaimer

This port is provided “as is” without warranty. Installing, flashing, and using it are at your own risk, including the risks of data loss, malfunction, and device damage. To the extent permitted by applicable law, the port maintainer is not liable for damage arising from its use. See the [GPLv2 text](LICENSE) for its warranty and liability terms.

## Licensing and upstream sources

The original adaptation files and documentation are licensed under **GPL-2.0-only**. Kernel patches follow the license of the affected Linux code and preserve existing notices and the `Linux-syscall-note` exception. Droidian and Debian packages and Android components have their own license terms. [Linux kernel licensing rules](https://www.kernel.org/doc/html/latest/process/license-rules.html).

The port builds on [Droidian](https://droidian.org/), the [LineageOS kernel for Xiaomi](https://github.com/LineageOS/android_kernel_xiaomi_msm8937), and an [IPv6 fix from the Android Common Kernel](https://android.googlesource.com/kernel/common/+/73155879b3c1ac3ace35208a54a3a160ec520bef).
