import asyncio
import network
import time


class WebServer:
    def __init__(self, strip, led_count, led_blink, ssid, password, settings, save_setting, patterns):
        self.strip = strip
        self.led_blink = led_blink
        self.ssid = ssid
        self.password = password
        self.settings = settings
        self.save_setting = save_setting
        self.patterns = patterns
        self.led_count = led_count
        self.pattern = None

    def get_color(self):
        """Get the current color from the settings."""
        return tuple(self.settings["color"])

    def webpage(self):
        """Generate the HTML webpage for the controller."""
        red, green, blue = self.get_color()
        hexcolor = "#{:02x}{:02x}{:02x}".format(red, green, blue)
        return f"""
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

                .shooting_star {{
                    background: repeating-linear-gradient(
                        45deg,
                        #b71c1c 0,
                        #b71c1c 25px,
                        #176b3a 25px,
                        #176b3a 50px,
                        #1c1cb7 50px,
                        #1c1cb7 75px
                    );
                    box-shadow: 0 0 20px rgba(255, 215, 0, 0.6);
                }}

                .shooting_star::before {{
                    content: "💫";
                    position: absolute;
                    color: yellow;
                    text-shadow:
                        0 0 4px white,
                        0 0 8px gold,
                        0 0 16px gold;
                    opacity: 0;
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

            <form action="./shooting_star">
                <button class="button shooting_star">
                    Shooting Star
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
        </html>"""

    def init_wifi(self):
        """Initialize the Wi-Fi connection using the provided SSID and password."""
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        wlan.connect(self.ssid, self.password)
        connection_timeout = 10
        while connection_timeout > 0:
            print(wlan.status())
            if wlan.status() >= 3:
                break
            connection_timeout -= 1
            print("Waiting for Wi-Fi connection...")
            time.sleep(1)

        if wlan.status() != 3:
            print("Failed to connect to Wi-Fi")
            return False

        network_info = wlan.ifconfig()
        print("Connection successful!")
        print("IP address:", network_info[0])
        return True

    async def handle_client(self, reader, writer):
        """Handle an incoming client connection and process HTTP requests.

        This method reads the HTTP request, determines the requested route,
        updates the pattern or color settings as needed, and sends the appropriate
        HTTP response back to the client.

        When changing a pattern or color, the new settings are saved to the settings file
        so it can be resumed again automatically after the controller is restarted.
        """
        request_line = await reader.readline()

        while await reader.readline() != b"\r\n":
            pass

        request = str(request_line, "utf-8").split()[1]
        path, _, query = request.partition("?")
        route = path.lstrip("/")
        redirect = False

        if route in self.patterns:
            self.save_setting("pattern", route)
            if self.pattern is not None:
                self.pattern.cancel()
            self.pattern = asyncio.create_task(
                self.patterns[route](self.strip, self.led_count, self.get_color)
            )
            redirect = True
        elif route == "stop":
            self.save_setting("pattern", None)
            if self.pattern is not None:
                self.pattern.cancel()
            self.pattern = None
            redirect = True
        elif route == "color" and query:
            for param in query.split("&"):
                name, separator, value = param.partition("=")
                if name == "color" and separator:
                    if value[:3].lower() == "%23":
                        value = "#" + value[3:]
                    if (
                        len(value) != 7
                        or value[0] != "#"
                        or any(char not in "0123456789abcdefABCDEF" for char in value[1:])
                    ):
                        raise ValueError("Invalid colour submitted")

                    color = [int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16)]
                    self.save_setting("color", color)
            redirect = True

        if redirect:
            writer.write("HTTP/1.0 302 Found\r\nLocation: /\r\n\r\n")
        else:
            writer.write("HTTP/1.0 200 OK\r\nContent-type: text/html; charset=utf-8\r\n\r\n")
            writer.write(self.webpage().encode("utf-8"))

        await writer.drain()
        await writer.wait_closed()
        print("Client Disconnected")

    async def blink_led(self):
        """Blink the onboard LED to indicate the controller is running."""
        while True:
            self.led_blink.toggle()
            await asyncio.sleep(0.5)

    async def run(self):
        """Run the web server and manage the LED patterns.

        This method initializes the saved pattern, sets up the Wi-Fi connection,
        starts the HTTP server, and periodically prints a status message.
        """
        saved_pattern = self.settings.get("pattern")
        if saved_pattern is not None:
            if not isinstance(saved_pattern, str) or saved_pattern not in self.patterns:
                raise ValueError("Invalid pattern in settings file: {}".format(saved_pattern))
            self.pattern = asyncio.create_task(
                self.patterns[saved_pattern](self.strip, self.led_count, self.get_color)
            )
            await asyncio.sleep_ms(0)
        else:
            self.strip.fill((0, 0, 0))
            self.strip.write()

        if not self.init_wifi():
            print("Exiting program.")
            return

        print("Setting up server")
        server = asyncio.start_server(self.handle_client, "0.0.0.0", 80)
        asyncio.create_task(server)
        asyncio.create_task(self.blink_led())

        while True:
            await asyncio.sleep(5)
            print("This message will be printed every 5 seconds")