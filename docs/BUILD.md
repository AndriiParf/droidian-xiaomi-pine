# Build and first boot

English · [Українська](BUILD.uk.md) · [README](../README.md)

These steps prepare a clean Droidian system on the first ext4 partition of an external microSD card. You need a Linux PC, an unlocked Redmi 7A (`pine`), a microSD card, Android Platform Tools, and Docker or an equivalent build environment. Back up Android and the data on your card first.

## 1. Build the kernel

Run these commands from the root of this repository. The build tree uses the original LineageOS kernel components, including vendor touchscreen files.

```sh
mkdir -p build
git clone --no-checkout --filter=blob:none https://github.com/LineageOS/android_kernel_xiaomi_msm8937.git build/lineage
git -C build/lineage switch --detach 704f6f08135c39728fcbe6f94b3956d911bb1801
git -C build/lineage apply "$(pwd)/kernel/kernel-changes.patch"
docker build -t pine-kernel-builder .
mkdir -p build/kernel
docker run --rm --network none --user "$(id -u):$(id -g)" \
  -v "$(pwd):/port:ro" -v "$(pwd)/build/kernel:/out" \
  pine-kernel-builder bash /port/scripts/build-kernel.sh /port/build/lineage /out
```

The output is `build/kernel/pine-Image.gz-dtb`. The script uses the full build #9 configuration and combines the Pine device tree, Pine overlay, and board identifiers required by the stock bootloader. The shared `msm8937` kernel tree also contains the code for the Pine target. The binary checksum depends on the toolchain and build metadata.

## 2. Prepare a clean microSD card

1. Download the [official Droidian 101, API 29, arm64 image](https://github.com/droidian-images/droidian/releases/tag/droidian/101.20261023). The verified archive `droidian-OFFICIAL-phosh-phone-rootfs-api29-arm64-101.20261023_20261022.zip` had SHA-256 `796acdda4dc99297a4c99669be364d68a697f625875a80732cc53765bbf7c9ea`.
2. Extract `data/rootfs.img` from the archive using `unzip -p`. Check that the first partition on the **external microSD card** is ext4. Mount the root filesystem image read-only with `mount -o loop,ro`. Copy its contents to the mounted card with `sudo rsync -aHAX --numeric-ids /path/to/source-mount/ /path/to/card-mount/`. The initramfs expects the root filesystem on `/dev/mmcblk1p1`.
3. In `etc/fstab` **on the card**, configure `/` with the card's ext4 filesystem UUID, the `ext4` filesystem type, and the `noatime` mount option. Replace any existing root entry. Find the UUID with `lsblk -o NAME,MODEL,SIZE,FSTYPE,UUID,MOUNTPOINTS`.
4. In the arm64 root filesystem, install `openssh-server` and `network-manager` from the signed Droidian/Debian repositories. Use an arm64 Linux host or a chroot with QEMU/binfmt configured. Create your user, install your public SSH key, and generate host keys with `ssh-keygen -A` **inside the card's root filesystem**. Change or lock the image's default passwords. Disable SSH password authentication and root login. Enable `ssh.service` and `NetworkManager.service` with `systemctl --root /path/to/card-mount enable …`. For headless operation, set `multi-user.target` with `systemctl --root /path/to/card-mount set-default multi-user.target`. The tested server configuration runs Debian without an Android LXC container.
5. For Wi-Fi, copy this repository's `rootfs/` contents onto the card with permissions preserved and enable `pine-wifi.service`. Copy `wcnss.mdt` and `wcnss.b*` from your stock MIUI to `/usr/lib/firmware/` on the card. Put the calibration files in `/usr/lib/firmware/wlan/prima/`. Use calibration and MAC data from your own device. After signing in over USB, create a Wi-Fi profile with `nmcli`.

### Optional QG service for battery-level reporting

The tested QG service uses the ARM32 `hvdcp_opti` executable and its Android 10 linker and libraries from the matching stock system. The systemd unit, udev rules, and wake-lock cleanup script are in `extras/qg/`. To use them, prepare your own chroot at `/opt/pine/qg` with `/vendor/bin/hvdcp_opti`, the matching Android linker and dependencies, and BusyBox in `/pinebin`. Create a separate writable directory at `/var/lib/pine/qg/persist` **on the microSD card**. The file layout and dependencies must match the executable and Android linker namespaces of your vendor build. Boot and networking can run independently of this service.

## 3. Build the boot image and test it in RAM

The packer needs Python 3, GNU cpio, xz, readelf, and AOSP `mkbootimg` on the PC. Use a statically linked ARM64 BusyBox, for example from Debian's `busybox-static:arm64` package. The shell, mount/umount, switch_root, ip, and poweroff applets are required.

```sh
python3 scripts/make-boot.py --kernel build/kernel/pine-Image.gz-dtb \
  --busybox /path/to/arm64/busybox --root-uuid FILESYSTEM_UUID \
  --output build/pine-boot.img
fastboot getvar product
fastboot boot build/pine-boot.img
```

Confirm the reported product is `pine` before running the last command. For USB SSH, set the PC's USB network interface to `192.168.77.1/24`. The phone uses `192.168.77.2`. If boot fails, hold Power and Volume Down to return to Fastboot. The initramfs refuses to mount a root partition with a different UUID.

The public initramfs was built and checked on a PC. It still needs an on-device boot test. Consider replacing only the `boot` partition after successful RAM tests. To return to MIUI after replacing it, use the original `boot.img` for your exact firmware version. The Android 10 / 2021-07 boot header is for bootloader compatibility. It does not indicate the kernel's security patch level.
