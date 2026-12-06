import asyncio


async def run(strip, led_count, get_color):
    """Run the Christmas pattern on the LED strip.

    Initializes the LED strip with a red and green pattern, then continuously rotates the colors along the strip.
    """
    try:
        delay = 200
        strip.fill((255, 0, 0))

        for i in range(0, led_count, 4):
            strip[i] = (0, 255, 0)

        while True:
            strip.write()
            await asyncio.sleep_ms(delay)

            end_color = strip[led_count - 1]
            for i in range(led_count - 1, 0, -1):
                strip[i] = strip[i - 1]
            strip[0] = end_color
    except asyncio.CancelledError:
        strip.fill((0, 0, 0))
        strip.write()