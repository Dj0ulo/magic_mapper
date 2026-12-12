#!/bin/sh
# Send the keys of a UEI codeset stored in the Magic Remote one by one, to find which key does what.
# Usage: sh ir_scan.sh <codeset> [first_key] [last_key]   ie sh ir_scan.sh M4105 0 255
# Point the remote at the device, and wake the remote up first (sends do nothing while it sleeps).
# On webOS 9 and older, replace "-t 1" with "-n 1".

if [ -z "$1" ]; then
    echo "Usage: sh $0 <codeset> [first_key] [last_key]"
    exit 1
fi
letter=$(printf "%s" "$1" | cut -c1)
number=$(printf "%s" "$1" | cut -c2- | sed 's/^0*//')
codeset=$(printf "0x%02x 0x%02x 0x%02x" "'$letter" $((number / 256)) $((number % 256)))
i=${2:-0}
last=${3:-255}

send_key() {
    hex=$(printf "0x%02x" "$1")
    printf "key %d... " "$1"
    luna-send -t 1 luna://com.webos.service.mrcu/ir/sendUeiIrCmd "{\"buttonState\":0,\"zipIrCodes\":\"$codeset $hex \",\"sendIrCommand\":\"sendIrCode\",\"changeByString\":0,\"zipIrCodeCount\":4,\"keyIndex\":0}" 2>&1 | grep -o '"returnValue": *[a-z]*'
}

send_key "$i"
while true; do
    printf "Enter = next, r = repeat, u = vol up, d = vol down, q = quit: "
    read answer
    case "$answer" in
        q) exit 0 ;;
        r) send_key "$i" ;;
        u) send_key 6 ;;
        d) send_key 7 ;;
        *)
            i=$((i + 1))
            [ "$i" -gt "$last" ] && exit 0
            send_key "$i"
            ;;
    esac
done
