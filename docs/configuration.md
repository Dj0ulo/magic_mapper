# Configuration

Magic Mapper is configured through `/home/root/magic_mapper/magic_mapper_config.json`.

Changes to `magic_mapper_config.json` take effect after restarting the script:

```sh
/var/lib/webosbrew/init.d/start_magic_mapper restart
```

---

## Settings

Settings live in the `magic_mapper_settings` object at the top of `magic_mapper_config.json`. Every setting is optional; omitted keys use their defaults. You should never need to edit `magic_mapper.py`.

```json
"magic_mapper_settings": {
  "block_mouse": false,
  "exclusive_mode": true,
  "ir_input_enabled": false,
  "ir_exclusive_mode": true
}
```

### Common settings

| Setting | Default | Description |
| --- | --- | --- |
| `block_mouse` | `false` | Prevent webOS from seeing the Magic Remote pointer. Requires `exclusive_mode`. See [Disabling the mouse](#disabling-the-mouse-experimental). |
| `exclusive_mode` | `true` | Take exclusive control of the Bluetooth remote so mapped buttons don't also trigger their normal behavior. Set to `false` if buttons behave strangely, though you won't be able to override app buttons or keys like `guide`. |
| `ir_input_enabled` | `false` | Also listen to the TV's IR receiver so mapped buttons keep working when Bluetooth is off. See [IR input](#ir-input). |
| `ir_exclusive_mode` | `true` | Take exclusive control of the IR receiver so mapped IR buttons don't also trigger their normal action. Requires `ir_input_enabled`. |

### Advanced device overrides

Normally these are detected automatically and don't need to be set:

| Setting | Default | Description |
| --- | --- | --- |
| `input_device_name` | `"LGE M-RCU - Builtin [0]"` | Input device to read (exact `Name=` from `/proc/bus/input/devices`). For IR remotes, use `ir_input_enabled` instead. |
| `ir_input_device_name` | `"LGE RCU"` | IR receiver device read when `ir_input_enabled` is `true` (exact `Name=` from `/proc/bus/input/devices`). |
| `output_device_name` | automatic | Input device used to forward unmapped presses in exclusive mode. Defaults to `"LGE M-RCU - Builtin [1]"` on webOS 10+, or `"LGE M-RCU - Builtin [2]"` on earlier versions (falling back to another Builtin device if missing). |

---

## Mapping buttons

Each top-level key (other than `magic_mapper_settings`) is a button name from the [Button List](buttons.md).

### Single action

```jsonc
"yellow": {
  "function": "cycle_energy_mode",   // Function name — see docs/functions.md
  "appId": "com.webos.app.hdmi1",    // Optional: only trigger when this app is in the foreground
  "inputs": {                        // Function-specific parameters
    "reverse_order": false,
    "notifications": true
  }
}
```

### Per-app mappings & fallback (`appId`)

A button can be mapped to a **list** of action objects. Matching entries run in order:

```jsonc
"guide": [
  {
    // Foreground app is HDMI2 -> send CEC EPG
    "function": "send_cec_button",
    "appId": "com.webos.app.hdmi2",
    "inputs": {
      "code": 18882565
    }
  },
  {
    // Foreground app is HDMI1 -> call Home Assistant webhook
    "function": "curl",
    "appId": "com.webos.app.hdmi1",
    "inputs": {
      "url": "http://homeassistant.local:8123/api/webhook/lg-webos-remote-guide-button-hdmi1"
    }
  },
  {
    // No appId -> always runs regardless of foreground app
    "function": "curl",
    "inputs": {
      "url": "http://homeassistant.local:8123/api/webhook/lg-webos-remote-guide-button-generic"
    }
  },
  {
    // Special appId "!" -> runs only if no earlier app-specific entry matched (like `default` in a switch)
    // Place this after all app-specific entries
    "function": "curl",
    "appId": "!",
    "inputs": {
      "url": "http://homeassistant.local:8123/api/webhook/lg-webos-remote-guide-button-default"
    }
  }
]
```

If no entry matches due to `appId`, the keypress is passed through to webOS. To swallow the keypress for all other apps instead, add a fallback entry:

```json
{
  "function": "disabled",
  "appId": "!"
}
```

### Multi-step sequences & delays

List entries can include an optional `"delay"` (in seconds, decimals allowed) to wait before running that step. Other buttons continue working while a delayed sequence runs.

For example, open Netflix, wait 5 seconds, then press OK to select the first profile:

```json
"red": [
  {
    "function": "launch_app",
    "inputs": {
      "app_id": "netflix"
    }
  },
  {
    "function": "press_button",
    "delay": 5,
    "inputs": {
      "button": "ok"
    }
  }
]
```

### Disabling a button

To completely disable a button (requires `"exclusive_mode": true`):

```json
"netflix": "disabled"
```

---

## Common recipes

### Overriding app buttons (e.g. Prime -> Plex)

1. Run `list_apps.py` over SSH on the TV (uploaded automatically by `utils/deploy.sh`) to find the app ID:
   - C9 / CX: `python /home/root/magic_mapper/list_apps.py`
   - C1 / C2+: `python3 /home/root/magic_mapper/list_apps.py`

   It prints app names alongside their IDs, e.g. `Plex : cdp-30`.

2. Add the mapping to your config and re-deploy:

   ```json
   "prime": {
     "function": "launch_app",
     "inputs": {
       "app_id": "cdp-30"
     }
   }
   ```

### Short-press input switching

If you prefer short-press shortcuts over LG's long-press Quick Select, use `launch_app` with an HDMI app ID:

```json
"1": {
  "function": "launch_app",
  "inputs": {
    "app_id": "com.webos.app.hdmi3"
  }
}
```

### Disabling the mouse (experimental)

Set `"block_mouse": true` in `magic_mapper_settings` (requires `"exclusive_mode": true`). This prevents webOS from seeing pointer activation from the remote. It does not disable the gyro sensor inside the remote itself. Because of how this works, erratic behavior is possible — please [open an issue](https://github.com/andrewfraley/magic_mapper/issues) if you run into problems.

---

## IR input

When Bluetooth is off, the Magic Remote falls back to infrared (IR), which arrives on the TV's IR receiver rather than the Bluetooth input device. Enable `ir_input_enabled` so mapped buttons keep working over IR (for example, letting a button mapped to [`toggle_bluetooth`](functions.md#toggle_bluetooth) turn Bluetooth back on):

```json
"magic_mapper_settings": {
  "ir_input_enabled": true
}
```

Notes:

- Tested on LG C9 (webOS 4) and C2 (webOS 7).
- IR presses trigger mappings whether Bluetooth is on or off. While Bluetooth is connected, the Magic Remote does not also send IR, so buttons don't double-fire.
- Mappings also trigger from other IR remotes sending the same codes (such as universal remotes).
- By default (`"ir_exclusive_mode": true`), mapped IR presses are intercepted so they don't also perform their default TV action. Set `"ir_exclusive_mode": false` if IR keys misbehave.
- Only IR-capable buttons work over IR. Numbers (`0`–`9`), volume, channel up/down, arrows, OK, and back send the same codes over IR and Bluetooth. To check other buttons, disable Bluetooth, press them, and look for `device: LGE RCU` and `code:` in `/tmp/magic_mapper.log`.
- If your TV's IR receiver isn't named `LGE RCU`, set `ir_input_device_name` to the exact `Name=` from `/proc/bus/input/devices`.
