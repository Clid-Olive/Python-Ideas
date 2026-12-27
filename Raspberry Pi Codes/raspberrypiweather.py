import time
import ssl
import wifi            # needs a Pico 2 W
import socketpool
import busio
import board
import digitalio
import adafruit_requests
from adafruit_max7219 import matrices

# TYPE YOUR WI-FI DETAILS BETWEEN THE QUOTES
# (delete them before you share this file)
WIFI_NAME = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# 1. Set up one 8x8 MAX7219 screen
spi = busio.SPI(clock=board.GP2, MOSI=board.GP3)
cs = digitalio.DigitalInOut(board.GP5)
display = matrices.Matrix8x8(spi, cs)
display.brightness(8)

# If the text is sideways or upside down, try 1, 2 or 3
ROTATION = 0
display.framebuf.rotation = ROTATION

# Button between GP15 and GND: value is False while pressed
button = digitalio.DigitalInOut(board.GP15)
button.switch_to_input(pull=digitalio.Pull.UP)

# 3 wide x 5 tall characters, "#" means LED on
GLYPHS = {
    "0": ("###", "# #", "# #", "# #", "###"),
    "1": (" # ", "## ", " # ", " # ", "###"),
    "2": ("###", "  #", "###", "#  ", "###"),
    "3": ("###", "  #", "###", "  #", "###"),
    "4": ("# #", "# #", "###", "  #", "  #"),
    "5": ("###", "#  ", "###", "  #", "###"),
    "6": ("###", "#  ", "###", "# #", "###"),
    "7": ("###", "  #", "  #", "  #", "  #"),
    "8": ("###", "# #", "###", "# #", "###"),
    "9": ("###", "# #", "###", "  #", "###"),
    "-": ("   ", "   ", "###", "   ", "   "),
    "F": ("###", "#  ", "## ", "#  ", "#  "),
    "%": ("# #", "  #", " # ", "#  ", "# #"),
    "o": ("###", "# #", "###", "   ", "   "),
}

def draw_text(text, start_x=0):
    display.fill(0)
    for idx, ch in enumerate(text):
        art = GLYPHS.get(ch)
        if not art:
            continue
        char_x = start_x + idx * 4      # 3 columns + 1 space
        for r in range(5):
            for c in range(3):
                gx = char_x + c
                gy = r + 1              # move down to center it
                if art[r][c] == "#" and 0 <= gx < 8:
                    display.pixel(gx, gy, 1)
    display.show()

def show_step(text, duration=5.0):
    display.fill(0)
    display.show()
    time.sleep(0.2)
    width = len(text) * 4 - 1
    if width <= 8:                      # fits on the screen
        draw_text(text)
        time.sleep(duration - 0.2)
    else:                               # too wide (like 100), so scroll
        for x in range(8, -width, -1):
            draw_text(text, x)
            time.sleep(0.2)

# 2. Connect using the details at the top
draw_text("45")     # test number while connecting
print(f"Connecting to {WIFI}...")
wifi.radio.connect(WIFI_NAME, WIFI_PASSWORD)
print(f"Connected! IP: {wifi.radio.ipv4_address}")

# 3. Set up the HTTPS session
pool = socketpool.SocketPool(wifi.radio)
ssl_context = ssl.create_default_context()
requests = adafruit_requests.Session(pool, ssl_context)

url = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=39.7392&longitude=-104.9903"
    "&current=temperature_2m,relative_humidity_2m"
    "&temperature_unit=fahrenheit"
)
# Change this from denver to where ever you want it to show the weather from
def get_denver_weather():     
    resp = requests.get(url)
    data = resp.json()
    resp.close()
    curr = data["current"]
    temp = str(round(curr["temperature_2m"]))
    hum = str(round(curr["relative_humidity_2m"]))
    print(f"Updated Denver Weather -> {temp}°F | {hum}% humidity")
    return temp, hum

# 4. Wait for a button press, then show the weather once
display.fill(0)
display.show()

while True:
    if not button.value:        # button is pressed
        try:
            temp_str, hum_str = get_denver_weather()
            show_step(temp_str)
            show_step("oF")
            show_step(hum_str)
            show_step("%")
        except Exception as error:
            print("Weather failed:", error)
            show_step("--", duration=2.0)

        display.fill(0)         # screen off until the next press
        display.show()

    time.sleep(0.05)
