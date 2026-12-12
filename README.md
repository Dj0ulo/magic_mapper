# Magic Mapper

Remap buttons on your LG Magic Remote to control picture settings, launch apps, send IR/HDMI-CEC commands, call webhooks, and more — directly on your rooted LG webOS TV via [`luna-send`](https://www.webosose.org/docs/tools/commands/luna-send/).

> **Upgrading from an older version?** See [docs/upgrading.md](docs/upgrading.md) (especially if upgrading from before v1.7.0 or v1.0.0).

## What it can do

- **Display & Power:** Adjust OLED light, cycle/set energy savings modes, turn the screen off, toggle Eye Comfort (Reduce Blue Light), set Dynamic Tone Mapping, or show live resolution/refresh/HDR info.
- **Apps & Media:** Override app buttons (e.g. Prime -> Plex), switch HDMI inputs with short presses, or play a media URL in the built-in player.
- **Remote, IR & HDMI-CEC:** Simulate missing buttons (like Play/Pause), disable buttons, send Device Connector IR / RC-6 / ZipIR commands, send HDMI-CEC keys, or disable the Magic Remote pointer.
- **Network & Shell:** Call HTTP endpoints/webhooks via `curl` (e.g. Home Assistant), send TCP/UDP commands (e.g. Govee lights), or run shell commands on the TV.
- **System:** Toggle PicCap or Bluetooth (with optional IR input fallback so mapped buttons keep working while Bluetooth is off).

See the complete list with parameters and examples in [docs/functions.md](docs/functions.md).

## Supported TVs

Requires a **rooted** LG webOS TV. Likely works on any LG TV from 2018 onward:

- **Tested / reported working:** LG C9 (webOS 4), C2 (webOS 7), C4 (webOS 10), C5 (webOS 10), C6H (webOS 11)
- **Expected to work:** LG CX, C1, and similar models

## Installation

1. **Root your TV** and enable root SSH via the Homebrew Channel:
   - Try [rootmy.tv](https://rootmy.tv/) (may fail on newer firmware), or follow [this rooting guide](https://gist.github.com/throwaway96/e811b0f7cc2a705a5a476a8dfa45e09f) (for C2 SSH setup, see [this section](https://gist.github.com/throwaway96/e811b0f7cc2a705a5a476a8dfa45e09f#webos-722)).

2. **Edit your config** (`magic_mapper_config.json`, or copy one from `examples/`) and **deploy from your computer**:

   ```sh
   sh utils/deploy.sh <tv-ip>                       # uses ./magic_mapper_config.json
   sh utils/deploy.sh <tv-ip> path/to/config.json   # or a custom config file
   ```

   `utils/deploy.sh` validates the JSON, uploads the scripts (`magic_mapper.py`, `rc6.py`, `list_apps.py`, `start_magic_mapper`) and your config to the TV, starts Magic Mapper, and prints the startup log. Re-run it anytime you edit your config or update the repo.

   *(No `scp` on your TV, or installing directly over SSH? See the manual `wget` commands in [docs/upgrading.md](docs/upgrading.md#manual-install--upgrade-over-ssh).)*

### Managing the service

```sh
/var/lib/webosbrew/init.d/start_magic_mapper start|stop|restart
```

Logs are written to `/tmp/magic_mapper.log`. Always run `restart` after editing `magic_mapper_config.json`.

## Quick config example

```json
{
  "magic_mapper_settings": {
    "block_mouse": false,
    "exclusive_mode": true,
    "ir_input_enabled": false,
    "ir_exclusive_mode": true
  },
  "yellow": {
    "function": "cycle_energy_mode",
    "inputs": {
      "reverse_order": false,
      "notifications": true
    }
  },
  "prime": {
    "function": "launch_app",
    "inputs": {
      "app_id": "cdp-30"
    }
  },
  "netflix": "disabled"
}
```

Buttons also support per-app rules (`appId`) and multi-step sequences with `delay` — see [docs/configuration.md](docs/configuration.md).

## Documentation

| Guide | What's inside |
| --- | --- |
| [Configuration](docs/configuration.md) | Settings, per-app mappings, delayed sequences, overriding app buttons, input switching, disabling the mouse, and IR input |
| [Supported Functions](docs/functions.md) | Full reference of every function, its inputs, and JSON examples (plus IR codeset / RC-6 / ZipIR helpers) |
| [Button List](docs/buttons.md) | All supported remote button names and notes on long presses and key repeats |
| [Upgrading](docs/upgrading.md) | Upgrade commands and migration notes for v1.7.0 and v1.0.0 |
| [Troubleshooting & Extending](docs/troubleshooting.md) | Known issues, service logs/debugging, getting help, and adding custom functions |

## Similar projects

If you only need basic button remapping and simple `luna-send` commands, [LG Input Hook](https://repo.webosbrew.org/apps/org.webosbrew.inputhook) in the Homebrew app store is an easy-to-set-up alternative.

## Donations

If you love this project and want to donate, please donate to charity instead — local regional food banks are always in need of support.
