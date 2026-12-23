# Christmas Lights

MicroPython firmware that turns a Raspberry Pi Pico W into a Wi-Fi controller for a string of addressable LEDs. Choose patterns and colours from a web page, and upload new themes without connecting the board over USB.

## Features

- Built-in patterns: Spectrum, Christmas, Knight Rider and Flicker
- Colour picker, used by Knight Rider and Flicker
- Theme uploads over Wi-Fi, with errors shown on the web page
- Resumes the last pattern after a power cut

## Hardware

- A Raspberry Pi Pico with Wi-Fi, running [MicroPython](https://micropython.org/download/) (used with a Pico 2 W and MicroPython 1.29)
- A string of 100 WS2812-style (NeoPixel) LEDs, with its data line on GPIO 2
- An external power supply suited to the LEDs, with its ground connected to the Pico's ground

To use a different pin or number of LEDs, change `Pin(2)` or `LED_COUNT` in `main.py`. Colours are sent for LEDs that expect red, green, blue order; if red and green are swapped on yours, swap them in the pattern files.

## Setup

You need [`mpremote`](https://docs.micropython.org/en/latest/reference/mpremote.html) on your computer and the board connected over USB.

1. Create a `wifi.json` file. Keep it out of version control, as it contains your passwords.

   ```json
   {
     "ssid": "your-network",
     "password": "your-wifi-password",
     "upload_password": "choose-a-password"
   }
   ```

   Theme uploads are disabled if `upload_password` is left out.

2. Copy everything to the board and restart it:

   ```
   mpremote cp wifi.json *.py : + reset
   ```

3. Find the board's IP address in your router's device list, or in the output of `mpremote run main.py`.

4. Open `http://<device-ip>/` in a browser.

## Themes

A theme is a single `.py` file that defines `run`:

```python
import asyncio

display_name = "My Theme"


async def run(strip, led_count, get_color):
    try:
        while True:
            red, green, blue = get_color()
            strip.fill((green, red, blue))
            strip.write()
            await asyncio.sleep_ms(100)
    except asyncio.CancelledError:
        strip.fill((0, 0, 0))
        strip.write()
```

- `display_name` is optional. When provided, it is shown on the theme's button; otherwise the filename is used.
- Pixels are set as `(green, red, blue)`, while `get_color()` returns the chosen colour as `(red, green, blue)`.
- The loop must `await` regularly. If it doesn't, the lights and web page freeze.
- Handle `CancelledError` to turn the LEDs off when the theme is stopped.

There are examples in [`themes/`](themes).

### Uploading

Use "Upload theme" on the web page, or `curl`:

```
curl -T themes/shooting-star.py -H "X-Upload-Password: <password>" http://<device-ip>/themes/shooting-star
```

With `curl`, percent-encode any spaces or symbols in the password.

The theme starts immediately and gets its own button. Upload the same name again to replace it. Names can use lowercase letters, numbers, `-` and `_`, up to 32 characters, and files can be up to 16 KB.

A theme only resumes after a restart once it has run for 10 seconds. If a new theme freezes the board before then, turn the power off and on again to recover.

### Removing

There is no delete button. Connect over USB and run:

```
mpremote rm :themes/<name>.py + reset
```

## Security

The web page uses plain HTTP. Anyone on your network can change the pattern or colour, and an uploaded theme is code that runs on the board. Use an upload password you don't use elsewhere, and don't expose the board to the internet.

## Troubleshooting

- **The web page doesn't load:** the board waits about 10 seconds for Wi-Fi at startup and doesn't retry. Restart it, and check `wifi.json` if that doesn't help.
- **The page works but the lights are dark:** check the LED power supply, then the data and ground connections between the board and the LEDs. USB alone may not power the LEDs.
- **A theme stops or won't upload:** the error is shown on the web page.
