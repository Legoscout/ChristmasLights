import asyncio
import random


display_name = "Shooting Star"

async def run(strip, led_count, get_color):
    """Run the flicker pattern on the LED strip.

    Continuously updates the LED strip to display a flickering effect by randomly turning off LEDs.
    """
    try:
        delay = 200
        red = (0, 255, 0)
        green = (255, 0, 0)
        blue = (0, 0, 255)
        black = (0, 0, 0)
        white = (255, 255, 255)
        star_countdown = 50
        star_position = 0
        while True:

            for i in range(led_count):
                colour = random.random()
                if colour < 0.25:
                    strip[i] = black
                elif colour < 0.5:
                    strip[i] = red
                elif colour < 0.75:
                    strip[i] = green
                else:
                    strip[i] = blue

            if star_countdown > 0:
                star_countdown = star_countdown - 1

            if star_countdown == 0:
                strip[star_position] = white
                star_position = star_position + 1
                strip.write()
                await asyncio.sleep_ms(delay // 2)

                strip[star_position - 1] = black

                strip[star_position] = white
                star_position = star_position + 1
                strip.write()
                await asyncio.sleep_ms(delay // 2)

                if star_position == led_count:
                    star_countdown = 50
                    star_position = 0
            else:
                strip.write()
                await asyncio.sleep_ms(delay)
    except asyncio.CancelledError:
        strip.fill((0, 0, 0))
        strip.write()