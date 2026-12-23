import asyncio
import random


display_name = "Shooting Star (Reverse)"

async def run(strip, led_count, get_color):
    """Run the reversed shooting star pattern on the LED strip.

    A short white segment travels from the end to the start of an otherwise dark strip, then the strip stays dark for a
    random 1 to 10 seconds before the next one.
    """
    try:
        delay = 20
        length = 5

        while True:
            # Start and finish with the segment fully off the strip so that it slides in and out
            for head in range(led_count + length):
                strip.fill((0, 0, 0))
                for i in range(max(0, head - length + 1), min(led_count, head + 1)):
                    strip[led_count - 1 - i] = (255, 255, 255)
                strip.write()
                await asyncio.sleep_ms(delay)

            await asyncio.sleep_ms(random.randint(1000, 10000))
    except asyncio.CancelledError:
        strip.fill((0, 0, 0))
        strip.write()
