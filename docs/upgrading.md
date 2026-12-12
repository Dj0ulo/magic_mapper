# Upgrading

Read any version-specific notes below first, then pull the latest changes and re-deploy with `utils/deploy.sh`:

```sh
git pull
sh utils/deploy.sh <tv-ip> path/to/your_config.json
```

`utils/deploy.sh` stops the running service, uploads the updated scripts and your config, restarts Magic Mapper, and prints the startup log.

> Upgrading from a version **before 1.0.0**? The old `start_magic_mapper` didn't support `stop`/`start`, so reboot the TV after deploying.

---

## Manual install / upgrade over SSH

If you aren't deploying from a local checkout (or your TV doesn't support `scp`), download the files directly on the TV over SSH. You do **not** need to re-download `magic_mapper_config.json` when upgrading — your existing config will keep working.

```sh
/var/lib/webosbrew/init.d/start_magic_mapper stop
mkdir -p /home/root/magic_mapper
wget -O /home/root/magic_mapper/magic_mapper.py https://raw.githubusercontent.com/andrewfraley/magic_mapper/v1.8.0/magic_mapper.py
wget -O /home/root/magic_mapper/rc6.py https://raw.githubusercontent.com/andrewfraley/magic_mapper/v1.8.0/rc6.py
wget -O /home/root/magic_mapper/list_apps.py https://raw.githubusercontent.com/andrewfraley/magic_mapper/v1.8.0/list_apps.py
wget -O /var/lib/webosbrew/init.d/start_magic_mapper https://raw.githubusercontent.com/andrewfraley/magic_mapper/v1.8.0/start_magic_mapper
chmod +x /var/lib/webosbrew/init.d/start_magic_mapper
/var/lib/webosbrew/init.d/start_magic_mapper start
```

*(For a fresh manual install, also fetch the default config: `wget -O /home/root/magic_mapper/magic_mapper_config.json https://raw.githubusercontent.com/andrewfraley/magic_mapper/v1.8.0/magic_mapper_config.json`.)*

---

## Upgrading to 1.7.0

Magic Mapper now lives in its own folder (`/home/root/magic_mapper`) since it consists of multiple files. Move your existing files there before running the upgrade commands above:

```sh
mkdir -p /home/root/magic_mapper
mv /home/root/magic_mapper.py /home/root/magic_mapper_config.json /home/root/magic_mapper/
```

If you don't move them, the new `start_magic_mapper` still runs `/home/root/magic_mapper.py`, but be sure to download `rc6.py` alongside it or [`send_rc6`](functions.md#send_rc6) won't work.

---

## Upgrading to 1.0.0

**Breaking change:** Settings are no longer edited inside `magic_mapper.py`. If you modified any of these at the top of the old script, move them into the `magic_mapper_settings` section of `magic_mapper_config.json` (otherwise they reset to defaults):

| Old setting in `magic_mapper.py` | New setting in `magic_mapper_config.json` |
| --- | --- |
| `BLOCK_MOUSE = True` | `"block_mouse": true` |
| `EXCLUSIVE_MODE = False` | `"exclusive_mode": false` |
| `DEVICE_NAME = '...'` | `"input_device_name": "..."` |
| `OUTPUT_DEVICE_NAME = '...'` | `"output_device_name": "..."` *(usually no longer needed; auto-detected)* |

Example:

```json
{
  "magic_mapper_settings": {
    "block_mouse": true
  },
  "yellow": {
    "function": "cycle_energy_mode"
  }
}
```

Your existing button mappings don't need any changes. Also new in 1.0.0:

- Invalid button mappings are logged to `/tmp/magic_mapper.log` at startup and skipped instead of crashing on keypress.
- Fixed `Back` exiting the whole app instead of closing menus on webOS 10.
- `start_magic_mapper` automatically restarts Magic Mapper on crash and supports `start`, `stop`, and `restart`.
