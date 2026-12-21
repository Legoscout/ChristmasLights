# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

MicroPython firmware for a Wi-Fi Raspberry Pi Pico driving a 100-LED NeoPixel strip on GPIO 11, controlled from a web page the board serves on port 80.

## Running

There is no build, lint, test or dependency tooling in the repo. The code uses MicroPython-only modules and APIs (`machine`, `neopixel`, `network`, `asyncio.sleep_ms`), so it does not run under desktop Python.

All `.py` files go in the root of the board's filesystem, where `main.py` starts on boot. The repo doesn't prescribe a deployment tool; with `mpremote`:

```
mpremote cp *.py :        # copy to the board
mpremote run main.py      # run with output in the terminal (other modules must already be on the board)
```

Two JSON files live only on the board:

- `/wifi.json`: `{"ssid": "...", "password": "..."}`. Must be created by hand; startup fails without it. There is no `.gitignore`, so take care not to commit a local copy.
- `/settings.json`: written by the app; holds `color` (`[r, g, b]`) and `pattern` (a route name or null). It is what resumes the last pattern after a restart. Invalid contents raise `ValueError` at startup.

## Architecture

`main.py` loads settings, builds the strip and the `patterns` dict (name to coroutine function), and passes them to `WebServer` with a `save_setting` callback. `WebServer` owns all runtime state, including the single running pattern task.

The `patterns` keys are also the HTTP routes and the values persisted in `settings.json`. Requesting `/<pattern>` saves the name, cancels the current task and starts the new one; `/stop` and `/color?color=%23rrggbb` are handled separately. All of these are GETs that redirect to `/`.

Each pattern module exposes `async def run(strip, led_count, get_color)`, which:

- loops forever, and must await between frames because the web server shares the event loop;
- catches `asyncio.CancelledError` to blank the strip, which is how patterns are stopped;
- calls `get_color()` every frame if it uses the user's colour, since changing the colour does not restart the pattern (`flicker` and `knightrider` do this; `spectrum` and `xmas` have fixed colours).

To add a pattern: create the module, register it in `patterns` in `main.py`, and add a button (a form whose action is the route) to `WebServer.webpage()`. Buttons are hardcoded, not generated from `patterns`.

## Gotchas

- Pixels are written as `(green, red, blue)`, not RGB. Settings and `get_color()` use RGB, so swap when writing to the strip.
- `webpage()` is one large f-string, so literal CSS braces must be doubled (`{{ }}`).
- `init_wifi()` blocks the event loop with `time.sleep` for up to about 10 seconds, so a resumed pattern freezes on its first frame until it returns. If Wi-Fi fails, the server never starts, but the resumed pattern keeps running.
