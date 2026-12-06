import asyncio
import random


async def run(strip, led_count, get_color):
    """Run the flicker pattern on the LED strip.

    Continuously updates the LED strip to display a flickering effect by randomly turning off LEDs.
    """
    try:
        delay = 100
        flicker_chance = 0.4

        while True:
            red, green, blue = get_color()
            strip.fill((green, red, blue))

            for i in range(led_count):
                if random.random() < flicker_chance:
                    strip[i] = (0, 0, 0)

            strip.write()
            await asyncio.sleep_ms(delay)
    except asyncio.CancelledError:
        strip.fill((0, 0, 0))
        strip.write()