import asyncio
import time


async def run(strip, led_count, get_color):
    """Run the Knight Rider pattern on the LED strip.

    5 LEDs are used to create the moving effect. The first LED starts moving and gradually accelerates. Once that LED is
    up to speed, the next one starts moving, creating a trailing effect. Once all the lit LEDs are at the other end, they
    reverse direction and the process repeats, creating a continuous back-and-forth motion.
    """
    try:
        delay = 50
        indexes = [0, 1, 2, 3, 4]
        direction = -1

        while True:
            if direction == -1:
                first_index = 4
                last_index = 0
                end_point = led_count - 5
                acceleration = 1
                max_speed = 3
            else:
                first_index = 0
                last_index = 4
                end_point = 4
                acceleration = -1
                max_speed = -3

            speed = [0, 0, 0, 0, 0]

            while indexes[last_index] != end_point:
                for i in range(first_index, last_index + direction, direction):
                    speed[i] += acceleration
                    if abs(speed[i]) > abs(max_speed):
                        speed[i] = max_speed
                    else:
                        break

                strip.fill((0, 0, 0))

                for i in range(first_index, last_index + direction, direction):
                    indexes[i] += speed[i]
                    if direction == -1 and indexes[i] >= led_count - i:
                        indexes[i] = led_count - len(indexes) + i
                    elif direction == 1 and indexes[i] < i:
                        indexes[i] = i

                    red, green, blue = get_color()
                    strip[indexes[i]] = (green, red, blue)

                strip.write()
                await asyncio.sleep_ms(delay)

            direction *= -1
    except asyncio.CancelledError:
        strip.fill((0, 0, 0))
        strip.write()