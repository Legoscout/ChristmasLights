import network
import asyncio
import socket
import time
import random
import json
import errno
from machine import Pin
from neopixel import NeoPixel

# Wi-Fi credentials
with open("/wifi.json", "r") as wifiFile:
    wifiSettings = json.load(wifiFile)
    ssid = wifiSettings.get("ssid", "")
    password = wifiSettings.get("password", "")

led_blink = Pin("LED")

# Define the strip pin number (2) and number of LEDs (100)
ledCount = 100
strip = NeoPixel(Pin(2), ledCount)

# Color for knightrider and flicker displays
SETTINGS_FILE = "/settings.json"
DEFAULT_COLOR = (255, 0, 0)

def load_settings():
    try:
        with open(SETTINGS_FILE, "r") as file:
            settings = json.load(file)
    except OSError as error:
        if error.errno == errno.ENOENT:
            # First run: the settings file doesn't exist yet.
            return {}
        raise

    if not isinstance(settings, dict):
        raise ValueError("Invalid settings file")
    return settings


def load_color():
    color = settings.get("color", list(DEFAULT_COLOR))
    if (
        not isinstance(color, list)
        or len(color) != 3
        or any(not isinstance(channel, int) or not 0 <= channel <= 255 for channel in color)
    ):
        raise ValueError("Invalid color in settings file")

    return tuple(color)


def save_setting(name, value):
    updated_settings = settings.copy()
    updated_settings[name] = value
    with open(SETTINGS_FILE, "w") as file:
        json.dump(updated_settings, file)
    settings[name] = value

settings = load_settings()
r, g, b = load_color()

# Currently executing pattern
pattern = None

async def spectrum():
    try:
        print("Starting spectrum pattern")
        
        # Variable for the fade speed
        delay = 5

        # Set up the spectrum
        maxIntensity = 255

        red = maxIntensity
        green = 0
        blue = 0

        ledsPerColor = ledCount // 3
        redStart = 0
        greenStart = ledsPerColor
        blueStart = ledsPerColor * 2
        gradient = maxIntensity // ledsPerColor

        for i in range(0, ledCount, 1):
            strip[i] = (green, red, blue)
            
            if i <= greenStart:
                red -= gradient
                green += gradient
            elif i <= blueStart:
                green -= gradient
                blue += gradient
            else:
                blue -= gradient
                red += gradient
                
        while True:
                
            # Write the data to the LED strip
            strip.write()
                
            # Delay
            await asyncio.sleep_ms(delay)
            
            # Rotate the colors
            endColor = strip[ledCount - 1]
            
            for i in range(ledCount - 1, 0, -1):
                strip[i] = strip[i - 1]
                
            strip[0] = endColor
    except asyncio.CancelledError:
        strip.fill((0,0,0))
        strip.write()
        
async def xmas():
    try:
        delay = 200
        strip.fill((255, 0, 0))
        
        for i in range(0, ledCount, 4):
            strip[i] = (0, 255, 0)
        
        while True:
                
            # Write the data to the LED strip
            strip.write()
                
            # Delay
            await asyncio.sleep_ms(delay)
            
            # Rotate the colors
            endColor = strip[ledCount - 1]
            
            for i in range(ledCount - 1, 0, -1):
                strip[i] = strip[i - 1]
                
            strip[0] = endColor
            
    except asyncio.CancelledError:
        strip.fill((0,0,0))
        strip.write()
        
async def knightrider():
    try:
        print("Starting knightrider pattern")
        
        global r
        global g
        global b
        delay = 50
        indexes = [0,1,2,3,4]
        direction = -1

        while True:
            # Work out where the stopping point will be
            if direction == -1:
                firstIndex = 4
                lastIndex = 0
                endPoint = ledCount - 5
                acceleration = 1
                maxSpeed = 3
            else:
                firstIndex = 0
                lastIndex = 4
                endPoint = 4
                acceleration = -1
                maxSpeed = -3

            # All lights are initially stopped
            speed = [0,0,0,0,0]

            # Keep moving the lights until we get to the end in this direction
            while indexes[lastIndex] != endPoint:
                # Accelerate the first light. Once it's at full speed, start
                # accelerating the next one
                for i in range(firstIndex, lastIndex + direction, direction):
                    speed[i] += acceleration
                    if abs(speed[i]) > abs(maxSpeed):
                        speed[i] = maxSpeed
                    else:
                        break
                    
                strip.fill((0, 0, 0))
                
                for i in range(firstIndex, lastIndex + direction, direction):
                    indexes[i] += speed[i]
                    if direction == -1 and indexes[i] >= ledCount - i:
                        indexes[i] = ledCount - len(indexes) + i
                    elif direction == 1 and indexes[i] < i:
                        indexes[i] = i
                        
                    strip[indexes[i]] = (g,r,b)
                    
                strip.write()
                print(indexes)
                
                await asyncio.sleep_ms(delay)
            
            if direction == 1:
                # Wait before repeating
                time.sleep(1)
                direction = -1
            else:
                direction = 1
    except asyncio.CancelledError:
        strip.fill((0,0,0))
        strip.write()
        
async def flicker():
    try:
        print("Starting flicker pattern")
            
        delay = 100
        flicker = 0.4

        while True:
            color = (g,r,b)
            strip.fill(color)
            
            for i in range(ledCount):
                if random.random() < flicker:
                    strip[i] = (0,0,0)
                    
            strip.write()
            await asyncio.sleep_ms(delay)
    except asyncio.CancelledError:
        strip.fill((0,0,0))
        strip.write()

PATTERNS = {
    "spectrum": spectrum,
    "xmas": xmas,
    "knightrider": knightrider,
    "flicker": flicker,
}

# HTML template for the webpage
def webpage():
    global r
    global g
    global b
    hexcolor = "#" + ("00" + hex(r)[2:])[-2:] + ("00" + hex(g)[2:])[-2:] + ("00" + hex(b)[2:])[-2:]
    
    html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Christmas Lights Controller</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">

            <style>
                body {{
                    background: #121212;
                    color: white;
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 20px;
                    text-align: center;
                }}

                h1 {{
                    margin-bottom: 0;
                    color: #66ccff;
                }}

                h2 {{
                    margin-top: 30px;
                    color: #cccccc;
                }}

                .card {{
                    max-width: 500px;
                    margin: auto;
                    background: #1e1e1e;
                    border-radius: 16px;
                    padding: 20px;
                    box-shadow: 0 0 20px rgba(0,0,0,0.5);
                }}

                .button {{
                    display: block;
                    width: 100%;
                    padding: 15px;
                    margin: 12px 0;
                    font-size: 18px;
                    font-weight: bold;
                    border: none;
                    border-radius: 12px;
                    cursor: pointer;
                    color: white;
                    transition: transform 0.15s, filter 0.15s;
                }}

                .button:hover {{
                    filter: brightness(1.2);
                }}

                .button:active {{
                    transform: scale(0.97);
                }}

        .spectrum {{
            background: linear-gradient(
                90deg,
                red,
                orange,
                yellow,
                green,
                cyan,
                blue,
                violet,
                red
            );
            background-size: 200% 100%;
            animation: rainbow 3s linear infinite;
        }}

        @keyframes rainbow {{
            from {{ background-position: 0% 0; }}
            to   {{ background-position: 200% 0; }}
        }}

        .xmas {{
            background: repeating-linear-gradient(
                45deg,
                #b71c1c 0,
                #b71c1c 25px,
                #176b3a 25px,
                #176b3a 50px
            );
            box-shadow: 0 0 20px rgba(255, 215, 0, 0.6);
        }}

        .knight {{
            position: relative;
            overflow: hidden;
            background: #000;
        }}

        .knight::before {{
            content: "";
            position: absolute;
            top: 10%;
            left: -8%;
            width: 8%;
            height: 80%;

            background: linear-gradient(
                to right,
                transparent,
                rgba(255,0,0,0.9),
                rgba(255,120,120,1),
                rgba(255,0,0,0.9),
                transparent
            );

            box-shadow:
                0 0 8px red,
                0 0 16px red,
                0 0 24px red;

            animation: kitt 1.2s linear infinite alternate;
        }}

        @keyframes kitt {{
            from {{
                left: -8%;
            }}

            to {{
                left: 100%;
            }}
        }}
        .knight span {{
            position: relative;
            z-index: 1;
        }}

        @keyframes scanner {{
            from {{
                left: -15%;
            }}

            to {{
                left: 90%;
            }}
        }}


        .flicker {{
            position: relative;
            overflow: hidden;
            background: linear-gradient(
                180deg,
                #ffb74d,
                #ff9800
            );
        }}

        .flicker::before,
        .flicker::after {{
            content: "✦";
            position: absolute;
            color: white;
            text-shadow:
                0 0 4px white,
                0 0 8px gold,
                0 0 16px gold;
            opacity: 0;
        }}

        .flicker::before {{
            left: 20%;
            top: 20%;
            animation: twinkle1 1.7s infinite;
        }}

        .flicker::after {{
            right: 20%;
            bottom: 20%;
            animation: twinkle2 2.3s infinite;
        }}

        @keyframes twinkle1 {{
            0%, 70%, 100% {{
                opacity: 0;
                transform: scale(0.5);
            }}

            75% {{
                opacity: 1;
                transform: scale(1.2);
            }}

            85% {{
                opacity: 0.6;
                transform: scale(0.8);
            }}
        }}

        @keyframes twinkle2 {{
            0%, 50%, 100% {{
                opacity: 0;
                transform: scale(0.3);
            }}

            55% {{
                opacity: 1;
                transform: scale(1.3);
            }}

            65% {{
                opacity: 0.5;
                transform: scale(0.9);
            }}
        }}

                .stop {{
                    background: #555555;
                }}

                .colour-picker {{
                    width: 100%;
                    height: 70px;
                    border: none;
                    border-radius: 12px;
                    cursor: pointer;
                }}

                .set-button {{
                    background: #2196f3;
                    margin-top: 15px;
                }}

        .button {{
            box-shadow: 0 0 15px rgba(255,255,255,0.2);
        }}

        .knight {{
            box-shadow: 0 0 20px rgba(255,0,0,0.7);
        }}

            </style>
        </head>

        <body>

        <div class="card">

            <h1>🎄 Christmas Lights</h1>

            <h2>Patterns</h2>

            <form action="./spectrum">
                <button class="button spectrum">
                    Spectrum
                </button>
            </form>

            <form action="./xmas">
                <button class="button xmas">
                    Christmas
                </button>
            </form>

            <form action="./knightrider">
                <button class="button knight">
                    <span>Knight Rider</span>
                </button>
            </form>

            <form action="./flicker">
                <button class="button flicker">
                    Flicker
                </button>
            </form>

            <form action="./stop">
                <button class="button stop">
                    Stop
                </button>
            </form>

            <h2>Colour</h2>

            <form action="./color">

                <input
                    type="color"
                    class="colour-picker"
                    name="color"
                    value="{hexcolor}"
                >

                <button class="button set-button">
                    Set Colour
                </button>

            </form>

        </div>

        </body>
        </html>
        """
    return str(html)

# Init Wi-Fi Interface
def init_wifi(ssid, password):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    # Connect to your network
    wlan.connect(ssid, password)
    # Wait for Wi-Fi connection
    connection_timeout = 10
    while connection_timeout > 0:
        print(wlan.status())
        if wlan.status() >= 3:
            break
        connection_timeout -= 1
        print('Waiting for Wi-Fi connection...')
        time.sleep(1)
    # Check if connection is successful
    if wlan.status() != 3:
        print('Failed to connect to Wi-Fi')
        return False
    else:
        print('Connection successful!')
        network_info = wlan.ifconfig()
        print('IP address:', network_info[0])
        return True

# Asynchronous functio to handle client's requests
async def handle_client(reader, writer):
    global state
    global pattern
    
    print("Client connected")
    request_line = await reader.readline()
    print('Request:', request_line)
    
    # Skip HTTP request headers
    while await reader.readline() != b"\r\n":
        pass
    
    request = str(request_line, 'utf-8').split()[1]
    redirect = False
    print('Request:', request)
    
    # Process the request and update variables
    pattern_name = request.split('?', 1)[0].lstrip('/')
    if pattern_name in PATTERNS:
        save_setting("pattern", pattern_name)
        if pattern is not None:
            pattern.cancel()

        pattern = asyncio.create_task(PATTERNS[pattern_name]())
        redirect = True
        
    elif request == '/stop?':
        save_setting("pattern", None)
        if pattern != None:
            pattern.cancel()
            
        pattern = None
        redirect = True
        
    elif request.startswith('/color?'):
        global r
        global g
        global b
        params = request.split('?')[1].split('&')
        for param in params:
            name = param.split('=')[0]
            value = param.split('=')[1]
            
            if name == 'color':
                # Browsers encode the leading # as %23 in the form query.
                if value[:3].lower() == "%23":
                    value = "#" + value[3:]

                if (
                    len(value) != 7
                    or value[0] != "#"
                    or any(char not in "0123456789abcdefABCDEF" for char in value[1:])
                ):
                    raise ValueError("Invalid colour submitted")

                new_r = int(value[1:3], 16)
                new_g = int(value[3:5], 16)
                new_b = int(value[5:7], 16)

                save_setting("color", [new_r, new_g, new_b])
                r, g, b = new_r, new_g, new_b
        
        redirect = True
        
    if redirect:
        writer.write('HTTP/1.0 302 Found\r\nLocation: /\r\n\r\n')
    else:
        # Generate HTML response
        response = webpage()

        # Send the HTTP response and close the connection
        writer.write('HTTP/1.0 200 OK\r\nContent-type: text/html; charset=utf-8\r\n\r\n')
        writer.write(response.encode("utf-8"))
        
    await writer.drain()
    await writer.wait_closed()
    print('Client Disconnected')
    
async def blink_led():
    while True:
        led_blink.toggle()  # Toggle LED state
        await asyncio.sleep(0.5)  # Blink interval

async def main():    
    global pattern

    saved_pattern = settings.get("pattern")
    if saved_pattern is not None:
        if not isinstance(saved_pattern, str) or saved_pattern not in PATTERNS:
            raise ValueError("Invalid pattern in settings file: {}".format(saved_pattern))
        pattern = asyncio.create_task(PATTERNS[saved_pattern]())
        await asyncio.sleep_ms(0)
    else:
        strip.fill((0, 0, 0))
        strip.write()

    if not init_wifi(ssid, password):
        print('Exiting program.')
        return
    
    # Start the server and run the event loop
    print('Setting up server')
    server = asyncio.start_server(handle_client, "0.0.0.0", 80)
    asyncio.create_task(server)
    asyncio.create_task(blink_led())
    
    while True:
        # Add other tasks that you might need to do in the loop
        await asyncio.sleep(5)
        print('This message will be printed every 5 seconds')
        

# Create an Event Loop
loop = asyncio.get_event_loop()
# Create a task to run the main function
loop.create_task(main())

try:
    # Run the event loop indefinitely
    loop.run_forever()
except Exception as e:
    print('Error occurred: ', e)
except KeyboardInterrupt:
    print('Program Interrupted by the user')



