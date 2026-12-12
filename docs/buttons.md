# Button List

Supported button names for `magic_mapper_config.json` and [`press_button`](functions.md#press_button).

## Behavior notes

- **Long presses:** Presses longer than 1 second are currently ignored. If a button has a built-in long-press action (such as `0`–`9` Quick Select) and you map it in `magic_mapper_config.json`, long pressing that button will no longer work.
- **Key repeats:** Holding down a mapped button (especially arrow keys) will not repeat the way it normally does.
- **Unlisted buttons:** If your remote has a button not listed below, stop the service and run `magic_mapper.py` manually over SSH — it prints every button code it receives so you can add it to `magic_mapper.py`.

## Known buttons

| Category | Button names |
| --- | --- |
| **Colors** | `red`, `green`, `yellow`, `blue` |
| **Numbers** | `0`, `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9` |
| **Volume & Channel** | `vol_up`, `vol_down`, `ch_up`, `ch_down`, `channels`, `channels_alt` *(non-magic remote)* |
| **Playback** | `play`, `pause`, `stop`, `record`, `rewind`, `fastforward` |
| **Navigation** | `up`, `down`, `left`, `right`, `ok`, `back`, `home`, `exit` *(non-magic remote, exits apps)* |
| **Apps** | `prime`, `netflix`, `disney`, `sling`, `lg_channels`, `rakuten` |
| **Voice & Assistants** | `voice`, `alexa`, `google`, `search`, `search_alt` *(non-magic remote)* |
| **Menus & Other** | `settings`, `guide`, `info`, `tv`, `sap`, `...`, `...alt` *(non-magic remote)*, `home_hub` *(LG C5 remote)*, `accessibility` *(LG C5 remote)* |
