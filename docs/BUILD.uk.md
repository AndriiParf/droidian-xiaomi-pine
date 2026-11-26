# Складання та пробний запуск

[English](BUILD.md) · Українська · [README](../README.uk.md)

Мета — завантажити чистий Droidian з першого ext4-розділу зовнішньої microSD. Потрібні Linux-ПК, Redmi 7A `pine` з розблокованим завантажувачем, microSD, Android Platform Tools, Docker або еквівалентні інструменти складання. Збережи копію Android і даних на карті.

## 1. Ядро

Команди виконуються з кореня цього репозиторію. Під час складання робоче дерево містить компоненти оригінального ядра LineageOS, включно з фірмовими файлами сенсорів.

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

Результат — `build/kernel/pine-Image.gz-dtb`. Використано повний конфіг #9. Скрипт об’єднує Pine DTB, Pine overlay та ідентифікатори плати, потрібні штатному завантажувачу. Назва спільного репозиторію ядра `msm8937` не змінює цільову модель. Точний бінарний хеш залежить від тулчейна й метаданих збірки.

## 2. Чиста microSD

1. Візьми [офіційний Droidian 101, API 29, arm64](https://github.com/droidian-images/droidian/releases/tag/droidian/101.20261023). Перевірений архів `droidian-OFFICIAL-phosh-phone-rootfs-api29-arm64-101.20261023_20261022.zip` мав SHA-256 `796acdda4dc99297a4c99669be364d68a697f625875a80732cc53765bbf7c9ea`.
2. Дістань `data/rootfs.img` з архіву через `unzip -p`. Переконайся, що перший розділ **зовнішньої карти** має ext4. Змонтуй образ rootfs у режимі читання `mount -o loop,ro`. Скопіюй його вміст на змонтований розділ карти через `sudo rsync -aHAX --numeric-ids /точка/джерела/ /точка/карти/`. Завантажувач має знайти корінь на `/dev/mmcblk1p1`.
3. У файлі `etc/fstab` **на карті** вкажи для `/` UUID її ext4, `ext4` і `noatime`. Заміняй наявний запис кореня, якщо він є. UUID можна прочитати через `lsblk -o NAME,MODEL,SIZE,FSTYPE,UUID,MOUNTPOINTS`.
4. У корені arm64 системи встанови `openssh-server` і `network-manager` з підписаних репозиторіїв Droidian/Debian. Для підготовки на ПК скористайся arm64 Linux або chroot з налаштованим QEMU/binfmt. Створи власного користувача, додай свій публічний SSH-ключ, згенеруй хостові ключі через `ssh-keygen -A` **всередині кореня карти**. Зміни або заблокуй початкові паролі з образу. Вимкни SSH-вхід паролем і SSH-вхід root. Увімкни `ssh.service` та `NetworkManager.service` через `systemctl --root /точка/карти enable …`. Для headless-режиму встанови `multi-user.target` через `systemctl --root /точка/карти set-default multi-user.target`. Випробувана серверна конфігурація запускає Debian без Android LXC.
5. Для Wi-Fi скопіюй вміст `rootfs/` цього репозиторію на карту зі збереженням режимів файлів і увімкни `pine-wifi.service`. Відповідні файли `wcnss.mdt`, `wcnss.b*` з власної штатної MIUI мають лежати в `/usr/lib/firmware/`, а файли калібрування — в `/usr/lib/firmware/wlan/prima/` на карті. Калібрування та MAC-дані беруться зі свого пристрою. Профіль Wi-Fi створи через `nmcli` після входу через USB.

### Необов’язковий QG для показників заряду

Перевірений QG використовує ARM32 `hvdcp_opti` і його Android 10 linker та бібліотеки з відповідної штатної системи. У `extras/qg/` є одиниця systemd, правила udev і скрипт очищення wake locks. Їх можна використати з власним підготовленим chroot у `/opt/pine/qg`, де є `/vendor/bin/hvdcp_opti`, сумісний Android linker, залежності та BusyBox у `/pinebin`. Створи окремий writable каталог `/var/lib/pine/qg/persist` **на microSD**. Файлова структура та залежності мають відповідати ELF і Android linker namespaces саме твого vendor. Звичайний запуск і мережа не залежать від цієї служби.

## 3. Boot-образ і RAM-тест

Для пакувальника на ПК потрібні Python 3, GNU cpio, xz, readelf і AOSP `mkbootimg`. Візьми статичний ARM64 BusyBox, наприклад із пакунка Debian `busybox-static:arm64`. Потрібні applets shell, mount/umount, switch_root, ip і poweroff.

```sh
python3 scripts/make-boot.py --kernel build/kernel/pine-Image.gz-dtb \
  --busybox /шлях/до/arm64/busybox --root-uuid UUID_ФАЙЛОВОЇ_СИСТЕМИ \
  --output build/pine-boot.img
fastboot getvar product
fastboot boot build/pine-boot.img
```

Перш ніж виконати останню команду, звір продукт `pine`. Для USB SSH признач інтерфейсу ПК `192.168.77.1/24`; телефон використовує `192.168.77.2`. У разі невдачі завантаження повернися до Fastboot кнопками Power і гучність −. Для карти з UUID, що не збігається, initramfs відмовиться монтувати корінь.

Публічний initramfs збирався та перевірявся на ПК. Його фактичний запуск на телефоні треба перевірити окремо. Постійну заміну лише розділу `boot` розглядай після успішних RAM-тестів. Для повернення MIUI після такої заміни використовуй оригінальний `boot.img` саме зі своєї версії прошивки. Заголовок Android 10 / 2021-07 у зібраному boot-образі потрібен для сумісності завантаження і не вказує дату оновлення безпеки Linux.
