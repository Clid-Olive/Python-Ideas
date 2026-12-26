import network, urequests, time, machine, picoscroll

# --- 1. USER CONFIGURATION ---
WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
TIMEZONE = "YOUR_TIMEZONE"    # e.g., "America/New_York", "Europe/London", "Asia/Tokyo"
LATITUDE = 0.00               # Your latitude (e.g., 40.71)
LONGITUDE = 0.00              # Your longitude (e.g., -74.01)
USE_CELSIUS = False           # True = Celsius, False = Fahrenheit
USE_12_HOUR = True            # True = 12-hour AM/PM, False = 24-hour time
BRIGHTNESS = 60               # Daytime LED brightness (5 to 255)
NIGHT_BRIGHTNESS = 2          # Dimmed brightness after sunset (1 to 255)
TEMP_OFFSET = -5.0            # Calibration offset for Pico chip self-heating
SCROLL_SPEED = 62             # Milliseconds per column (higher = slower scroll)

# --- 2. HARDWARE & FONT SETUP ---
scroll = picoscroll.PicoScroll()
temp_sensor = machine.ADC(4)  # Onboard RP2350 temperature sensor
MONTHS = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

# Bitmask 5px-tall font: (width, row0, row1, row2, row3, row4)
FONT = {
    '0': (3, 7,5,5,5,7), '1': (3, 2,6,2,2,7), '2': (3, 7,1,7,4,7), '3': (3, 7,1,7,1,7),
    '4': (3, 5,5,7,1,1), '5': (3, 7,4,7,1,7), '6': (3, 7,4,7,5,7), '7': (3, 7,1,1,2,2),
    '8': (3, 7,5,7,5,7), '9': (3, 7,5,7,1,7), 'A': (3, 2,5,7,5,5), 'B': (3, 6,5,6,5,6),
    'C': (3, 7,4,4,4,7), 'D': (3, 6,5,5,5,6), 'E': (3, 7,4,6,4,7), 'F': (3, 7,4,6,4,4),
    'G': (3, 7,4,5,5,7), 'H': (3, 5,5,7,5,5), 'I': (3, 7,2,2,2,7), 'J': (3, 1,1,1,5,7),
    'K': (3, 5,5,6,5,5), 'L': (3, 4,4,4,4,7), 'M': (5, 17,27,21,17,17), 'N': (4, 9,13,11,9,9),
    'O': (3, 7,5,5,5,7), 'P': (3, 7,5,7,4,4), 'Q': (3, 7,5,5,7,1), 'R': (3, 6,5,6,5,5),
    'S': (3, 7,4,7,1,7), 'T': (3, 7,2,2,2,2), 'U': (3, 5,5,5,5,7), 'V': (3, 5,5,5,5,2),
    'W': (5, 17,17,21,27,17), 'X': (3, 5,5,2,5,5), 'Y': (3, 5,5,2,2,2), 'Z': (3, 7,1,2,4,7),
    '-': (3, 0,0,7,0,0), '°': (3, 7,5,7,0,0), '%': (3, 5,1,2,4,5), '&': (3, 2,5,2,5,3),
    '.': (1, 0,0,0,0,1), ' ': (2, 0,0,0,0,0)
}

# --- 3. DISPLAY & SENSOR FUNCTIONS ---
def scroll_banner(text, brightness, delay_ms=SCROLL_SPEED):
    # Converts a string into vertical pixel columns and scrolls them across the 17x7 grid
    cols = []
    for ch in text.upper():
        g = FONT.get(ch, FONT[' '])
        w = g[0]
        for x in range(w):
            bit = 1 << (w - 1 - x)
            cols.append([bool(g[y + 1] & bit) for y in range(5)])
        cols.append([False] * 5)
    padded = [[False] * 5 for _ in range(17)] + cols + [[False] * 5 for _ in range(17)]
    for offset in range(len(padded) - 16):
        scroll.clear()
        for x in range(17):
            for y in range(5):
                if padded[offset + x][y]:
                    scroll.set_pixel(x, y + 1, brightness)
        scroll.show()
        time.sleep_ms(delay_ms)

def read_inside_temp():
    # Averages 10 ADC readings from the Pico's internal sensor and applies calibration offset
    total = sum(temp_sensor.read_u16() for _ in range(10))
    temp_c = 27 - ((total / 10) * (3.3 / 65535) - 0.706) / 0.001721
    return f"{round(temp_c + TEMP_OFFSET)}°C" if USE_CELSIUS else f"{round((temp_c * 9 / 5 + 32) + TEMP_OFFSET)}°F"

def weather_desc(code, is_day=1):
    # Translates Open-Meteo WMO weather codes into readable labels
    if code == 0: return "SUNNY" if is_day else "CLEAR"
    if code == 1: return "MAINLY CLEAR"
    if code == 2: return "PARTLY CLOUDY"
    if code == 3: return "OVERCAST"
    if code in (45, 48): return "FOGGY"
    if code in (51, 53): return "LIGHT DRIZZLE"
    if code == 55: return "DRIZZLE"
    if code in (56, 57): return "FREEZING DRIZZLE"
    if code == 61: return "LIGHT RAIN"
    if code == 63: return "RAIN"
    if code == 65: return "HEAVY RAIN"
    if code in (66, 67): return "FREEZING RAIN"
    if code == 71: return "LIGHT SNOW"
    if code == 73: return "SNOW"
    if code == 75: return "HEAVY SNOW"
    if code == 77: return "SLEET"
    if code in (80, 81, 82): return "RAIN SHOWERS"
    if code in (85, 86): return "SNOW SHOWERS"
    if code == 95: return "THUNDERSTORM"
    if code in (96, 99): return "STORM & HAIL"
    return ""

# --- 4. WI-FI & WEB API FUNCTIONS ---
def connect_wifi():
    # Connects to Wi-Fi and retries automatically every 15 seconds if unavailable
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)
    scroll_banner("WIFI...", BRIGHTNESS, 45)
    attempts = 0
    while not wlan.isconnected():
        time.sleep(0.5)
        attempts += 1
        if attempts > 30:
            scroll_banner("NO WIFI", BRIGHTNESS, 45)
            attempts = 0
            wlan.connect(WIFI_SSID, WIFI_PASSWORD)

def fetch_web_time():
    # Fetches local time (with automatic DST) and formatted date string from TimeAPI.io
    try:
        res = urequests.get("https://timeapi.io" + "/api/time/current/zone?timeZone=" + TIMEZONE)
        data = res.json()
        res.close()
        date_str = f"{data.get('dayOfWeek', '')[:3].upper()} {MONTHS[data['month']]} {data['day']} {data['year']}"
        return data["hour"], data["minute"], data["seconds"], date_str
    except Exception:
        return None

def parse_hhmm(iso_str):
    # Extracts (hour, minute) integers from an ISO timestamp string
    parts = iso_str.split("T")[1].split(":")
    return int(parts[0]), int(parts[1])

def fetch_weather_and_sun():
    # Fetches live weather, humidity, rain chance, and daily sunrise/sunset from Open-Meteo
    unit = "celsius" if USE_CELSIUS else "fahrenheit"
    sym = "C" if USE_CELSIUS else "F"
    host = "https://" + "api." + "open-meteo.com"
    tz_enc = TIMEZONE.replace("/", "%2F")
    url = f"{host}/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}&current=temperature_2m,relative_humidity_2m,precipitation_probability,weather_code,is_day&daily=sunrise,sunset&temperature_unit={unit}&timezone={tz_enc}"
    try:
        res = urequests.get(url)
        data = res.json()
        res.close()
        cur = data["current"]
        cond = weather_desc(cur["weather_code"], cur.get("is_day", 1))
        daily = data.get("daily", {})
        sunrise = parse_hhmm(daily["sunrise"][0]) if "sunrise" in daily else (7, 0)
        sunset = parse_hhmm(daily["sunset"][0]) if "sunset" in daily else (17, 0)
        return f"{round(cur['temperature_2m'])}°{sym}  {cond}  HUM {round(cur['relative_humidity_2m'])}%  RAIN {round(cur['precipitation_probability'])}%", sunrise, sunset
    except Exception:
        return "NO DATA", None, None

def is_night_time(hour, minute, sunrise, sunset):
    # Returns True if current time is before sunrise or after sunset
    now_m = hour * 60 + minute
    return now_m < (sunrise[0] * 60 + sunrise[1]) or now_m >= (sunset[0] * 60 + sunset[1])

# --- 5. CLOCK RENDERING ---
def draw_char(char, x_off, y_off, brightness):
    # Draws a single character from FONT at the given (x, y) offset
    g = FONT.get(char, FONT[' '])
    w = g[0]
    for y in range(5):
        for x in range(w):
            if g[y + 1] & (1 << (w - 1 - x)):
                scroll.set_pixel(x_off + x, y_off + y, brightness)

def draw_clock(hour, minute, show_colon, brightness, is_12h):
    # Renders HH:MM digits and blinking center colon onto the 17x7 matrix
    scroll.clear()
    if is_12h:
        hour = hour % 12
        if hour == 0: hour = 12
        h_str = f"{hour:2d}"
    else:
        h_str = f"{hour:02d}"
    m_str = f"{minute:02d}"
    draw_char(h_str[0], 0, 1, brightness)
    draw_char(h_str[1], 4, 1, brightness)
    if show_colon:
        scroll.set_pixel(8, 2, brightness)
        scroll.set_pixel(8, 4, brightness)
    draw_char(m_str[0], 10, 1, brightness)
    draw_char(m_str[1], 14, 1, brightness)
    scroll.show()

# --- 6. INITIAL BOOT & SYNC ---
connect_wifi()
scroll_banner("SYNC...", BRIGHTNESS, 40)
synced = fetch_web_time()
while not synced:
    time.sleep(2)
    synced = fetch_web_time()

hour, minute, second, date_str = synced
_, sunrise, sunset = fetch_weather_and_sun()
if sunrise is None: sunrise, sunset = (7, 0), (17, 0)

day_brightness = BRIGHTNESS
night_mode = is_night_time(hour, minute, sunrise, sunset)
BRIGHTNESS = NIGHT_BRIGHTNESS if night_mode else day_brightness
draw_clock(hour, minute, second % 2 == 0, BRIGHTNESS, USE_12_HOUR)

last_tick = time.ticks_ms()
last_sync = time.ticks_ms()

# --- 7. MAIN LOOP (BUTTONS, CLOCK TICK & HOURLY SYNC) ---
while True:
    now = time.ticks_ms()
    btn_a = scroll.is_pressed(picoscroll.BUTTON_A)
    btn_b = scroll.is_pressed(picoscroll.BUTTON_B)
    btn_x = scroll.is_pressed(picoscroll.BUTTON_X)
    btn_y = scroll.is_pressed(picoscroll.BUTTON_Y)

    # A + B: Manual Night Mode toggle
    if btn_a and btn_b:
        night_mode = not night_mode
        BRIGHTNESS = NIGHT_BRIGHTNESS if night_mode else day_brightness
        draw_clock(hour, minute, second % 2 == 0, BRIGHTNESS, USE_12_HOUR)
        time.sleep(0.4)
    # X + Y: Toggle 12-hour / 24-hour format
    elif btn_x and btn_y:
        USE_12_HOUR = not USE_12_HOUR
        draw_clock(hour, minute, second % 2 == 0, BRIGHTNESS, USE_12_HOUR)
        time.sleep(0.4)
    # Button A: Scroll full date with year
    elif btn_a:
        time.sleep(0.08)
        if scroll.is_pressed(picoscroll.BUTTON_B): continue
        scroll_banner(date_str, max(15, BRIGHTNESS), SCROLL_SPEED)
        draw_clock(hour, minute, second % 2 == 0, BRIGHTNESS, USE_12_HOUR)
    # Button B: Scroll live outdoor weather + indoor room temperature
    elif btn_b:
        time.sleep(0.08)
        if scroll.is_pressed(picoscroll.BUTTON_A): continue
        b_level = max(15, BRIGHTNESS)
        scroll_banner("...", b_level, 40)
        report, new_rise, new_set = fetch_weather_and_sun()
        if new_rise: sunrise, sunset = new_rise, new_set
        scroll_banner(f"{report}  INSIDE TEMP {read_inside_temp()}", b_level, SCROLL_SPEED)
        draw_clock(hour, minute, second % 2 == 0, BRIGHTNESS, USE_12_HOUR)

