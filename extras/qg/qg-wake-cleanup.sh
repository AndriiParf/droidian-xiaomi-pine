#!/pinebin/busybox sh
# SPDX-License-Identifier: GPL-2.0-only
# Only release locks belonging to this original vendor charging-policy process.
for name in $(/pinebin/busybox cat /sys/power/wake_lock); do
    case "$name" in
        CHG_PLCY_*_WL) printf '%s' "$name" > /sys/power/wake_unlock ;;
    esac
done
