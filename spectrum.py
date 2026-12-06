import asyncio


async def run(strip, led_count, get_color):
    """Run the spectrum pattern on the LED strip.

    Initializes the LED strip with a gradient spectrum of colors, then gradually rotates the colors along the strip.
    """
    try:
        delay = 5
        max_intensity = 255

        red = max_intensity
        green = 0
        blue = 0

        leds_per_color = led_count // 3
        red_start = 0
        green_start = leds_per_color
        blue_start = leds_per_color * 2
        gradient = max_intensity // leds_per_color

        for i in range(led_count):
            strip[i] = (green, red, blue)

            if i <= green_start:
                red -= gradient
                green += gradient
            elif i <= blue_start:
                green -= gradient
                blue += gradient
            else:
                blue -= gradient
                red += gradient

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