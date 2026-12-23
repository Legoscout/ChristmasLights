import asyncio
import errno
import json

from machine import Pin
from neopixel import NeoPixel

import flicker
import knightrider
import spectrum
import theme_store
import xmas
import shooting_star
from web_server import WebServer


SETTINGS_FILE = "/settings.json"
DEFAULT_COLOR = (255, 0, 0)
LED_COUNT = 100

def load_settings():
    """Load the settings from the settings file.
    
    If the settings file does not exist, an empty dictionary will be returned.
    """
    try:
        with open(SETTINGS_FILE, "r") as file:
            settings = json.load(file)
    except OSError as error:
        if error.errno == errno.ENOENT:
            return {}
        raise

    if not isinstance(settings, dict):
        raise ValueError("Invalid settings file")
    return settings

def load_color(settings):
    """Load the default color from the settings file.
    
    If the settings file does not contain a valid color, the default color will be used.
    """
    color = settings.get("color", list(DEFAULT_COLOR))
    if (
        not isinstance(color, list)
        or len(color) != 3
        or any(not isinstance(channel, int) or not 0 <= channel <= 255 for channel in color)
    ):
        raise ValueError("Invalid color in settings file")
    return color


def save_setting(settings, name, value):
    """Save a setting to the settings file.

    The setting will be updated in the provided settings dictionary and written to the settings file.
    """
    updated_settings = settings.copy()
    updated_settings[name] = value
    with open(SETTINGS_FILE, "w") as file:
        json.dump(updated_settings, file)
    settings[name] = value


async def main():
    """Main entry point for the program.
    
    Connects to the Wi-Fi network and starts the web server.
    """
    with open("/wifi.json", "r") as wifi_file:
        wifi_settings = json.load(wifi_file)

    settings = load_settings()
    settings["color"] = load_color(settings)

    strip = NeoPixel(Pin(11), LED_COUNT)
    led_blink = Pin("LED")
    patterns = {
        "spectrum": spectrum.run,
        "xmas": xmas.run,
        "knightrider": knightrider.run,
        "flicker": flicker.run,
        "shooting_star": shooting_star.run
    }

    web_server = WebServer(
        strip,
        LED_COUNT,
        led_blink,
        wifi_settings.get("ssid", ""),
        wifi_settings.get("password", ""),
        settings,
        lambda name, value: save_setting(settings, name, value),
        patterns,
        theme_store.load_themes(),
        wifi_settings.get("upload_password", ""),
    )
    await web_server.run()


loop = asyncio.get_event_loop()
loop.create_task(main())

try:
    loop.run_forever()
except Exception as error:
    print("Error occurred: ", error)
except KeyboardInterrupt:
    print("Program Interrupted by the user")