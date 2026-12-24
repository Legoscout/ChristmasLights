import asyncio
import random


display_name = "Shooting Star"

async def run(strip, led_count, get_color):
    """Run the flicker pattern on the LED strip.

    Continuously updates the LED strip to display a flickering effect by randomly turning off LEDs.
    """
    try:
        delay = 200
        red = (0, 128, 0)
        green = (128, 0, 0)
        blue = (0, 0, 128)
        black = (0, 0, 0)
        white = (255, 255, 255)
        star_countdown = 0
        star_position = 0
        star_speed = 3
        star_length = 7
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
                # Write the star
                for t in range(star_length):
                    if star_position - t >= 0:
                        strip[star_position - t] = white
                strip.write()
                await asyncio.sleep_ms(delay // 2)

                # After a shorter pause, write the star again in the next position
                # and resets the previous leds
                if star_position + star_speed < led_count:
                    # Turns "off" the LEDs where the star was
                    for t in range(star_length):
                        if star_position - t >= 0:
                            strip[star_position - t] = black
                    
                    # Moves the star forwards
                    star_position = star_position + star_speed

                    # Displays the star in the new position
                    for t in range(star_length):
                        if star_position - t >= 0:
                            strip[star_position - t] = white

                    # Moves the star again
                    star_position = star_position + star_speed
                    strip.write()
                    await asyncio.sleep_ms(delay // 2)

                # Reset the star when we get to the end
                if star_position >= led_count:
                    star_countdown = 15
                    star_position = 0
            else:
                strip.write()
                await asyncio.sleep_ms(delay)
    except asyncio.CancelledError:
        strip.fill((0, 0, 0))
        strip.write()