# Supported Functions

All functions below can be used as the `"function"` value in `magic_mapper_config.json`.

## Contents

- **Display & Power:** [`cycle_energy_mode`](#cycle_energy_mode) · [`set_energy_mode`](#set_energy_mode) · [`reduce_oled_light` / `increase_oled_light`](#reduce_oled_light--increase_oled_light) · [`set_oled_backlight`](#set_oled_backlight) · [`screen_off`](#screen_off) · [`toggle_eye_comfort`](#toggle_eye_comfort) · [`set_dynamic_tone_mapping`](#set_dynamic_tone_mapping) · [`show_display_info`](#show_display_info)
- **Apps & Media:** [`launch_app`](#launch_app) · [`play_media`](#play_media)
- **Remote & IR:** [`press_button`](#press_button) · [`send_ir_command`](#send_ir_command) · [`send_ir_codeset_key`](#send_ir_codeset_key) · [`send_rc6`](#send_rc6) · [`send_zipir`](#send_zipir)
- **HDMI-CEC:** [`send_cec_button`](#send_cec_button)
- **Network & Shell:** [`curl`](#curl) · [`send_tcp_command`](#send_tcp_command) · [`send_udp_command`](#send_udp_command) · [`run_command`](#run_command)
- **System:** [`toggle_piccap`](#toggle_piccap) · [`toggle_bluetooth`](#toggle_bluetooth)

---

## Display & Power

### `cycle_energy_mode`

Cycles through energy savings modes (`min`, `med`, `max`, `off`).

**Inputs:**
- `reverse_order` (bool, default `false`): Reverse the cycle order.
- `notifications` (bool, default `false`): Show a toast notification on change (the TV's energy consumption warning cannot be disabled).

```json
"yellow": {
  "function": "cycle_energy_mode",
  "inputs": {
    "reverse_order": false,
    "notifications": true
  }
}
```

### `set_energy_mode`

Sets a specific energy savings mode.

> Note: `"screen_off"` has been reported not to work on CS models; use [`screen_off`](#screen_off) instead.

**Inputs:**
- `mode` (string, required): One of `"off"`, `"min"`, `"med"`, `"max"`, `"auto"`, `"screen_off"`.
- `notifications` (bool, default `false`): Show a toast notification on change.

```json
"green": {
  "function": "set_energy_mode",
  "inputs": {
    "mode": "auto",
    "notifications": true
  }
}
```

### `reduce_oled_light` / `increase_oled_light`

Decreases or increases the OLED light level.

**Inputs:**
- `increment` (int, default `10`): Amount to change by.
- `disable_energy_savings` (bool, default `true`): Turn off Energy Savings Mode when adjusting.

```json
"red": {
  "function": "reduce_oled_light",
  "inputs": {
    "increment": 10
  }
}
```

### `set_oled_backlight`

Sets the OLED backlight to an exact value.

**Inputs:**
- `backlight` (int, required): Value from `0` to `100`.
- `notifications` (bool, default `false`): Show a toast notification on change.

```json
"3": {
  "function": "set_oled_backlight",
  "inputs": {
    "backlight": 50,
    "notifications": true
  }
}
```

### `screen_off`

Turns the panel off without powering down the TV. Press any button other than power or volume to wake it.

**Inputs:** None.

```json
"9": {
  "function": "screen_off"
}
```

### `toggle_eye_comfort`

Toggles Eye Comfort Mode (also called Reduce Blue Light).

**Inputs:**
- `notifications` (bool, default `false`): Show a toast notification on change.

```json
"blue": {
  "function": "toggle_eye_comfort",
  "inputs": {
    "notifications": false
  }
}
```

### `set_dynamic_tone_mapping`

Sets the Dynamic Tone Mapping mode.

**Inputs:**
- `value` (string, required): `"on"`, `"off"`, or `"HGIG"`.

```json
"6": {
  "function": "set_dynamic_tone_mapping",
  "inputs": {
    "value": "HGIG"
  }
}
```

### `show_display_info`

Shows a toast with the current input/app, video resolution, refresh rate, and HDR status without leaving what you're watching (e.g. `HDMI4: 2560x1440 @ 119 Hz, SDR` or `Netflix: 3840x2160 @ 23.9 Hz, HDR (Dolby Vision)`). Shows `No video info` if none is reported.

**Inputs:** None.

```json
"0": {
  "function": "show_display_info"
}
```

---

## Apps & Media

### `launch_app`

Launches a webOS app or input. Use [`list_apps.py`](configuration.md#overriding-app-buttons-eg-prime---plex) to discover app IDs.

**Inputs:**
- `app_id` (string, required): The app ID to launch.

```json
"1": {
  "function": "launch_app",
  "inputs": {
    "app_id": "netflix"
  }
}
```

### `play_media`

Plays a video, audio, or image URL in the TV's built-in media player (the same player used for DLNA casting).

**Inputs:**
- `url` (string, required): `http(s)` URL of the media file or stream.
- `media_type` (string, default `"VIDEO"`): `"VIDEO"`, `"AUDIO"`, or `"IMAGE"` (case-insensitive).

```json
"4": {
  "function": "play_media",
  "inputs": {
    "url": "http://192.168.1.50:8000/video.mp4",
    "media_type": "VIDEO"
  }
}
```

---

## Remote & IR

### `press_button`

Simulates pressing another remote button. Useful for mapping `play` and `pause` onto remotes that don't have them.

> Note: Some apps (like Netflix) toggle play/pause with `"play"` alone, while others (like Plex) need separate `"play"` and `"pause"` buttons.

**Inputs:**
- `button` (string, required): Button name from the [Button List](buttons.md).

```json
"4": {
  "function": "press_button",
  "inputs": {
    "button": "play"
  }
},
"5": {
  "function": "press_button",
  "inputs": {
    "button": "pause"
  }
}
```

### `send_ir_command`

Sends an IR command to a device configured in the TV's Device Connector (e.g. toggling power on an optical soundbar).

**Inputs:**
- `tv_input` (string, required): Input the device is connected to, e.g. `"optical"` or `"hdmi3"`.
- `keycode` (string, required): IR keycode to send, e.g. `"IR_KEY_POWER"`.
- `device_type` (string, required): Device type, e.g. `"audio"`.

Known keycodes for `"audio"`: `IR_KEY_POWER`, `IR_KEY_VOLUP`, `IR_KEY_VOLDOWN`, `IR_KEY_AINFO`, `IR_KEY_INPUT`, `IR_KEY_REW`, `IR_KEY_FF`.

```json
"0": {
  "function": "send_ir_command",
  "inputs": {
    "tv_input": "optical",
    "keycode": "IR_KEY_POWER",
    "device_type": "audio"
  }
}
```

### `send_ir_codeset_key`

*Experimental.* Sends any UEI key number from a device configured in the TV's Device Connector, including keys the TV doesn't expose through [`send_ir_command`](#send_ir_command).

**Inputs:**
- `codeset` (string, required): UEI codeset ID, e.g. `"M4105"`.
- `key` (int, required): UEI key number in that codeset (`1` = power, `6` = vol up, `7` = vol down; others vary by codeset).

**Finding your codeset:** run `luna-send -n 1 luna://com.webos.service.mrcu/ir/getCurrentSavedCodeSetId '{}'` on the TV (use `-t 1` on webOS 10+). For example, `"0x4d 0x10 0x09"` decodes to `M` (`0x4d`) + `4105` (`0x1009`) = `M4105`.

```json
"alexa": {
  "function": "send_ir_codeset_key",
  "inputs": {
    "codeset": "M4105",
    "key": 19
  }
}
```

#### Finding a key number

Two helper scripts in `utils/` run on the TV:

```sh
wget -O /tmp/decode_ir_codesets.py https://raw.githubusercontent.com/andrewfraley/magic_mapper/v1.8.0/utils/decode_ir_codesets.py
wget -O /tmp/ir_scan.sh https://raw.githubusercontent.com/andrewfraley/magic_mapper/v1.8.0/utils/ir_scan.sh
```

- **`decode_ir_codesets.py`** decodes the IR signals each key sends:
  1. Run `ls-monitor > /tmp/ir.log 2>&1`, set up the device in Device Connector (answer "No" to power tests to inspect additional codesets), then stop `ls-monitor` with `Ctrl+C`.
  2. Run `python3 /tmp/decode_ir_codesets.py /tmp/ir.log` to list keys with protocol, address, and command (RC-5, RC-6, and NEC are decoded; others show raw timings). Only the codeset you select has all keys listed.
- **`ir_scan.sh`** sends each key in a codeset one by one: `sh /tmp/ir_scan.sh M4105`. Wake the remote and point it at the device first.

### `send_rc6`

*Experimental.* Makes the Magic Remote transmit any RC-6 (mode 0) IR code without setting up a device. Requires `rc6.py` next to `magic_mapper.py`.

**Inputs:**
- `address` (int or string, required): RC-6 address, e.g. `4` or `"0x04"`.
- `command` (int or string, required): RC-6 command, e.g. `199` or `"0xc7"`.

[`decode_ir_codesets.py`](#finding-a-key-number) can show the address and command of a device's keys.

```json
"alexa": {
  "function": "send_rc6",
  "inputs": {
    "address": "0x04",
    "command": "0xc7"
  }
}
```

### `send_zipir`

*Experimental.* Makes the Magic Remote transmit an IR signal from a raw UEI ZipIR blob (any protocol). For RC-6, [`send_rc6`](#send_rc6) is simpler.

**Inputs:**
- `zipir` (string, required): Hex-encoded ZipIR blob.

```json
"alexa": {
  "function": "send_zipir",
  "inputs": {
    "zipir": "030000004b1c1df168024d00010000000000000100021009000000000023ffff00000025000000ad93104a34ca6e0b03781bc61b48b25c72491b91d0e490002698144a6cddb3b79a741145"
  }
}
```

To generate an RC-6 (mode 0) ZipIR blob on the TV or any machine with Python:

```sh
python3 /home/root/magic_mapper/rc6.py 0x04 0xc7
```

Blobs captured via `ls-monitor` (the `zipIrCodes` field of a `transferZipIr` call, without `0x` prefixes or spaces) also work for any protocol.

---

## HDMI-CEC

### `send_cec_button`

*Experimental.* Sends an HDMI-CEC button code to the active input device (e.g. sending Home to a Fire TV or Nvidia Shield without opening the `...` menu).

**Inputs:**
- `code` (int, required): CEC key code.

| Code | Action |
| --- | --- |
| `16777344` | Play |
| `16777349` | Pause |
| `16777345` | Stop |
| `16777413` | Reverse |
| `16777474` | Fast Forward |
| `18882560` | Power |
| `18882561` | Home |
| `18882563` | Input select |
| `18882565` | TV guide |
| `18882566` | Menu |

```json
"...": {
  "function": "send_cec_button",
  "inputs": {
    "code": 18882561
  }
}
```

---

## Network & Shell

### `curl`

Calls `curl` with the given URL and options.

**Inputs:**
- `url` (string, required): URL to request.
- `method` (string, default `"GET"`): HTTP method (`curl -X`).
- `data` (string, optional): Request body (`curl -d`).
- `headers` (string or list of strings, optional): Header(s) (`curl -H`).

Simple GET request:

```json
"7": {
  "function": "curl",
  "inputs": {
    "url": "http://simple_url.example.com"
  }
}
```

Home Assistant webhook POST with JSON:

```json
"9": {
  "function": "curl",
  "inputs": {
    "url": "http://homeassistant.localdomain:8123/api/webhook/your-webhook-id",
    "method": "POST",
    "data": "{\"somekey\": \"somevalue\"}",
    "headers": "Content-Type: application/json"
  }
}
```

### `send_tcp_command`

Sends a raw TCP payload to an IP address and port.

**Inputs:**
- `ip` (string, required): Target IP address.
- `port` (int, required): Target port.
- `command` (string, required): Payload string to send.
- `timeout` (float, default `5.0`): Socket timeout in seconds.

```json
"red": {
  "function": "send_tcp_command",
  "inputs": {
    "ip": "192.168.1.123",
    "port": 55443,
    "command": "{\"id\":1,\"method\":\"toggle\",\"params\":[]}",
    "timeout": 10
  }
}
```

### `send_udp_command`

Sends a UDP datagram to an IP address and port.

**Inputs:**
- `ip` (string, required): Target IP address.
- `port` (int, required): Target port.
- `command` (string or object, required): Payload to send. JSON objects are serialized automatically.

Example: turn on a Govee light (enable "LAN Control" in the Govee Home app first; use `"value": 0` to turn off):

```json
"alexa": {
  "function": "send_udp_command",
  "inputs": {
    "ip": "192.168.1.124",
    "port": 4003,
    "command": { "msg": { "cmd": "turn", "data": { "value": 1 } } }
  }
}
```

### `run_command`

Runs a shell command on the TV via `/bin/sh` (pipes and redirections work) and logs its output.

> Note: Other button presses wait until the command finishes. For long-running commands, background them with `> /dev/null 2>&1 &`.

**Inputs:**
- `command` (string, required): Command line to run.

```json
"alexa": {
  "function": "run_command",
  "inputs": {
    "command": "/home/root/govee_on.sh"
  }
}
```

---

## System

### `toggle_piccap`

Toggles the webOSBrew PicCap service on or off (requires PicCap to be installed).

**Inputs:** None.

```json
"blue": {
  "function": "toggle_piccap"
}
```

### `toggle_bluetooth`

Toggles the webOS Bluetooth service (`webos-bluetooth-service`) on or off. Detects systemd or upstart automatically.

> **Important:** Turning Bluetooth off puts the Magic Remote into IR-only mode. To turn Bluetooth back **on** from the remote, enable [`ir_input_enabled`](configuration.md#ir-input) and bind this to an IR-capable button (such as `0`–`9`). Otherwise, re-enable Bluetooth over SSH (`systemctl start webos-bluetooth-service.service`, or `start webos-bluetooth-service` on older TVs like the C9), by rebooting, or with the webOS Bluetooth Disabler app.

**Inputs:**
- `notifications` (bool, default `false`): Show a toast with the new Bluetooth state.

```json
"8": {
  "function": "toggle_bluetooth",
  "inputs": {
    "notifications": true
  }
}
```
