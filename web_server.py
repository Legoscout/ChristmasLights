import asyncio
import io
import network
import sys
import time

import theme_store


# How long an uploaded theme must run before it will be resumed after a restart
THEME_CONFIRM_SECONDS = 10


def format_error(error):
    """Format an exception, including its traceback, as a string."""
    buffer = io.StringIO()
    sys.print_exception(error, buffer)
    return buffer.getvalue()


def escape_html(text):
    """Escape text for safe inclusion in the webpage."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def quote(text):
    """Percent-encode text in the same way as JavaScript's encodeURIComponent."""
    safe = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.!~*'()"
    return "".join(chr(byte) if byte in safe else "%{:02X}".format(byte) for byte in text.encode("utf-8"))


class WebServer:
    def __init__(self, strip, led_count, led_blink, ssid, password, settings, save_setting, patterns,
                 themes, upload_password):
        self.strip = strip
        self.led_blink = led_blink
        self.ssid = ssid
        self.password = password
        self.settings = settings
        self.save_setting = save_setting
        self.patterns = patterns
        self.led_count = led_count
        self.themes = themes
        self.upload_password = upload_password
        self.pattern = None
        self.last_error = ""

    def get_color(self):
        """Get the current color from the settings."""
        return tuple(self.settings["color"])

    def webpage(self):
        """Generate the HTML webpage for the controller."""
        red, green, blue = self.get_color()
        hexcolor = "#{:02x}{:02x}{:02x}".format(red, green, blue)
        theme_buttons = "".join(
            '<form action="./{0}"><button class="button theme">{0}</button></form>'.format(name)
            for name in sorted(self.themes)
        )
        error_message = ""
        if self.last_error:
            error_message = '<pre class="error">{}</pre>'.format(escape_html(self.last_error))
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

                .theme {{
                    background: #7b1fa2;
                }}

                .field {{
                    display: block;
                    width: 100%;
                    box-sizing: border-box;
                    margin: 12px 0;
                    font-size: 16px;
                }}

                .error {{
                    text-align: left;
                    white-space: pre-wrap;
                    color: #ff8a80;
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

            {error_message}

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

            {theme_buttons}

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

            <h2>Upload theme</h2>

            <form id="upload">
                <input class="field" type="file" id="file" accept=".py" required>
                <input class="field" type="password" id="password" placeholder="Upload password" required>
                <button class="button set-button">
                    Upload and run
                </button>
                <pre class="error" id="result"></pre>
            </form>

        </div>

        <script>
            document.getElementById("upload").onsubmit = async (event) => {{
                event.preventDefault();
                const result = document.getElementById("result");
                const file = document.getElementById("file").files[0];
                const name = file.name.replace(/[.]py$/, "").toLowerCase();
                result.textContent = "Uploading...";
                try {{
                    const response = await fetch("/themes/" + encodeURIComponent(name), {{
                        method: "PUT",
                        headers: {{
                            "X-Upload-Password": encodeURIComponent(document.getElementById("password").value)
                        }},
                        body: await file.arrayBuffer()
                    }});
                    if (response.ok) {{
                        location.reload();
                    }} else {{
                        result.textContent = await response.text();
                    }}
                }} catch (error) {{
                    result.textContent = "Upload failed: " + error;
                }}
            }};
        </script>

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

    def start_pattern(self, name):
        """Start the named pattern or uploaded theme, replacing the one currently running."""
        if self.pattern is not None:
            self.pattern.cancel()
        self.last_error = ""
        run = self.patterns.get(name) or self.themes[name]
        self.pattern = asyncio.create_task(self.run_pattern(name, run))

    async def run_pattern(self, name, run):
        """Run a pattern, recording any error so that it can be shown on the webpage."""
        try:
            await run(self.strip, self.led_count, self.get_color)
        except Exception as error:
            self.last_error = "{} failed:\n{}".format(name, format_error(error))
            print(self.last_error)

    def select_pattern(self, name):
        """Start a pattern at the user's request and save it to be resumed after a restart.

        An uploaded theme that never yields would hang the controller, so it is only saved once it has run for a while.
        Until then nothing will be resumed, meaning that a hang can be recovered from by power cycling.
        """
        if name in self.patterns:
            self.save_setting("pattern", name)
            self.start_pattern(name)
        else:
            self.save_setting("pattern", None)
            self.start_pattern(name)
            asyncio.create_task(self.confirm_theme(name, self.pattern))

    async def confirm_theme(self, name, task):
        """Save an uploaded theme as the current pattern if it is still running after the confirmation period."""
        await asyncio.sleep(THEME_CONFIRM_SECONDS)
        if self.pattern is task and not task.done():
            self.save_setting("pattern", name)

    async def receive_theme(self, name, headers, reader):
        """Receive, check, save and start an uploaded theme, returning the HTTP status and message."""
        try:
            length = int(headers.get("content-length", ""))
        except ValueError:
            return "411 Length Required", "Content-Length is required"
        if not 0 <= length <= theme_store.MAX_THEME_SIZE:
            return "413 Payload Too Large", "Themes are limited to {} bytes".format(theme_store.MAX_THEME_SIZE)
        body = await reader.readexactly(length)

        if not self.upload_password:
            return "403 Forbidden", "Uploads are disabled: set upload_password in /wifi.json"
        if headers.get("x-upload-password") != quote(self.upload_password):
            return "403 Forbidden", "Incorrect upload password"
        if not theme_store.is_valid_name(name):
            return "400 Bad Request", "Theme names may only use a-z, 0-9, _ and -, up to 32 characters"
        if name in self.patterns or name in ("stop", "color"):
            return "409 Conflict", "{} is a built-in name, please choose another".format(name)

        try:
            source = body.decode("utf-8")
            run = theme_store.compile_theme(source)
        except Exception as error:
            return "400 Bad Request", format_error(error)

        theme_store.save_theme(name, source)
        self.themes[name] = run
        self.select_pattern(name)
        return "200 OK", "Uploaded {}".format(name)

    async def handle_client(self, reader, writer):
        """Handle a client connection, making sure that it is always closed."""
        try:
            await self.handle_request(reader, writer)
        except Exception as error:
            print("Request failed:", format_error(error))
        finally:
            writer.close()
            await writer.wait_closed()
            print("Client Disconnected")

    async def handle_request(self, reader, writer):
        """Read an HTTP request and send the appropriate response.

        Determines the requested route and updates the pattern or color settings as needed, or stores an uploaded theme.

        When changing a pattern or color, the new settings are saved to the settings file
        so it can be resumed again automatically after the controller is restarted.
        """
        request_line = await reader.readline()
        if not request_line:
            return

        headers = {}
        while True:
            line = await reader.readline()
            if line in (b"\r\n", b"\n", b""):
                break
            header, _, value = str(line, "utf-8").partition(":")
            headers[header.strip().lower()] = value.strip()

        method, request = str(request_line, "utf-8").split()[:2]
        path, _, query = request.partition("?")
        route = path.lstrip("/")
        redirect = False

        if method == "PUT" and route.startswith("themes/"):
            status, message = await self.receive_theme(route[len("themes/"):], headers, reader)
            writer.write("HTTP/1.0 {}\r\nContent-type: text/plain; charset=utf-8\r\n\r\n".format(status).encode("utf-8"))
            writer.write((message + "\n").encode("utf-8"))
            await writer.drain()
            return

        if route in self.patterns or route in self.themes:
            self.select_pattern(route)
            redirect = True
        elif route == "stop":
            self.save_setting("pattern", None)
            if self.pattern is not None:
                self.pattern.cancel()
            self.pattern = None
            self.last_error = ""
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
        if saved_pattern in self.patterns or saved_pattern in self.themes:
            self.start_pattern(saved_pattern)
            await asyncio.sleep_ms(0)
        else:
            if saved_pattern is not None:
                print("Ignoring unknown saved pattern:", saved_pattern)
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