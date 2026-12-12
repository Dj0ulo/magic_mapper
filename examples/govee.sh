#!/bin/sh
# Turn a Govee light on or off through the Govee cloud API.
# Usage: govee.sh on|off
# Reads GOVEE_API_KEY, GOVEE_SKU and GOVEE_DEVICE from govee.env next to this script.

. "$(dirname "$0")/govee.env"

case "$1" in
    on) value=1 ;;
    off) value=0 ;;
    *) echo "usage: $0 on|off" >&2; exit 1 ;;
esac

# The key goes through stdin so it never shows up in the process list or the logs
printf 'Govee-API-Key: %s\n' "$GOVEE_API_KEY" | curl -s -w " HTTP %{http_code}\n" -X POST \
    -H @- \
    -H "Content-Type: application/json" \
    -d "{\"requestId\": \"magic_mapper\", \"payload\": {\"sku\": \"$GOVEE_SKU\", \"device\": \"$GOVEE_DEVICE\", \"capability\": {\"type\": \"devices.capabilities.on_off\", \"instance\": \"powerSwitch\", \"value\": $value}}}" \
    https://openapi.api.govee.com/router/api/v1/device/control
