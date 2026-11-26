# SPDX-License-Identifier: GPL-2.0-only
# Pure selection guards shared by the initramfs and host acceptance tests.
pine_root_uuid() {
    set -f
    pine_seen=0
    pine_uuid=
    for pine_word in $1; do
        case "$pine_word" in
            pine.root=UUID=*)
                pine_seen=$((pine_seen + 1))
                pine_uuid=${pine_word#pine.root=UUID=}
                ;;
            pine.root=*) return 1 ;;
        esac
    done
    [ "$pine_seen" = 1 ] || return 1
    case "$pine_uuid" in
        ????????-????-????-????-????????????) ;;
        *) return 1 ;;
    esac
    pine_hex=$(printf '%s' "$pine_uuid" | tr -d '-')
    [ "${#pine_hex}" = 32 ] || return 1
    case "$pine_hex" in *[!0-9a-f]*) return 1 ;; esac
    printf '%s' "$pine_uuid"
}

pine_root_matches() {
    [ "$1" = /dev/mmcblk1p1 ] || return 1
    [ "$2" = SD ] || return 1
    pine_wanted=$(printf '%s' "$3" | tr -d '-')
    [ "${#pine_wanted}" = 32 ] && [ "$pine_wanted" = "$4" ]
}
