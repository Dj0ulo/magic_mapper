# Troubleshooting & Extending

## Starting, stopping, and logs

`start_magic_mapper` runs Magic Mapper in the background, writes output to `/tmp/magic_mapper.log`, and automatically restarts the script if it exits. If it crashes 5 times within 30 seconds (for example due to invalid JSON), it stops retrying — check `/tmp/magic_mapper.log` for details.

```sh
/var/lib/webosbrew/init.d/start_magic_mapper stop     # stop Magic Mapper
/var/lib/webosbrew/init.d/start_magic_mapper start    # start it again
/var/lib/webosbrew/init.d/start_magic_mapper restart  # reload after config edits
```

Killing the Python process directly (even with `kill -9`) will only cause `start_magic_mapper` to restart it — always use `stop`.

To debug interactively over SSH:

```sh
/var/lib/webosbrew/init.d/start_magic_mapper stop
python3 /home/root/magic_mapper/magic_mapper.py   # or `python` on C9/CX
```

---

## Known issues

- **Mouse activation:** Some buttons automatically activate the pointer. You can disable it with [`block_mouse`](configuration.md#disabling-the-mouse-experimental), though this disables the pointer completely.
- **Unmapped buttons misbehaving (webOS 10+):** On webOS 10, forwarding presses through `LGE M-RCU - Builtin [2]` caused `Back` to exit apps instead of closing menus, so `LGE M-RCU - Builtin [1]` is chosen automatically on webOS 10+. If unmapped buttons behave strangely, try setting [`output_device_name`](configuration.md#advanced-device-overrides) to the other Builtin device and [open an issue](https://github.com/andrewfraley/magic_mapper/issues).
- **Long presses:** Mapping a button with a built-in long-press action (like `0`–`9`) disables its long-press behavior.
- **Exclusive mode side effects:** Magic Mapper takes exclusive control of the remote input device by default. If unexpected behavior occurs, set `"exclusive_mode": false` in [settings](configuration.md#settings) (note that disabling exclusive mode prevents blocking default actions on app buttons or `guide`).

---

## Getting help

- Open an issue: https://github.com/andrewfraley/magic_mapper/issues
- Browse existing & closed issues: https://github.com/andrewfraley/magic_mapper/issues?q=is%3Aissue

---

## Adding custom functions

Function names in `magic_mapper_config.json` map directly to functions in `magic_mapper.py`. To add your own:

1. Define a function in `magic_mapper.py` (above the `# Private Functions` marker) taking a single `inputs` dict.
2. Add its name to `CONFIG_FUNCTIONS` (only listed functions can be invoked from config).
3. Reference it in `magic_mapper_config.json`:

```json
"yellow": {
  "function": "your_new_function_name",
  "inputs": {
    "some_param": "value"
  }
}
```

Helpful references for `luna-send`:
- [Example luna-send endpoints and payloads](https://gist.github.com/Ircama/1f29c2d2def75da6604756a3c91a8ab4)
- [webOS OSE LS2 API documentation](https://www.webosose.org/docs/reference/ls2-api/ls2-api-index/)

If you build something useful to others, pull requests are welcome!

---

## TODO

- Support running a set of commands on Power On (not just full boot) to apply power-on defaults.
- Support separate actions for short vs. long button presses (presses longer than 1s are currently ignored).
