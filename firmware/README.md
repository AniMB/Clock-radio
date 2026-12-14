# Clock-Radio Firmware (MicroPython / Raspberry Pi Pico W)

MicroPython firmware for the Raspberry Pi Pico W (`RP2040` + `CYW43439` Wi-Fi) driving the SPI OLED display, `RDA5807M` FM tuner, physical push-button, and local SoftAP HTTP control interface.

## Target Platform & Dependencies

- **Target MCU / Board:** Raspberry Pi Pico W (RP2040)
- **Runtime:** MicroPython (uses `machine`, `utime`, `network`, `_thread`, `socket`, `json`, `framebuf`, `micropython`)
- **External Hardware Dependencies:**
  - `1.3"` SPI OLED display (`128×64`, SH1106-compatible `0x02` column offset in [libraries/ssd1306.py](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/firmware/libraries/ssd1306.py)) on `SPI(0)`
  - `RDA5807M` FM tuner module on `I2C(1)` (`0x10`)
  - Tactile pushbutton `SW1` on `GP0` (internal pull-up, active-low)

## Deployable File Layout

Upload **only the contents of `firmware/`** (excluding `.vscode/` and `__pycache__/`) to the root filesystem of the Pico W:

```text
/                       (Pico W flash root)
├── mi69.py             # Main entry point (run directly or import from main.py)
├── web_data.json       # Runtime state persistence file
├── config/
│   ├── __init__.py
│   ├── resources.py    # Thread locks (_lock for JSON I/O, _edit_lock for web Edit mode)
│   └── secrets.py      # Local Wi-Fi AP credentials (copy from secrets.example.py; gitignored)
├── libraries/
│   ├── __init__.py
│   ├── display.py      # SPI0 OLED initialization
│   ├── radio.py        # RDA5807M I2C driver wrapper
│   └── ssd1306.py      # MicroPython SSD1306/SH1106 framebuffer driver
└── web_connectivity/
    ├── __init__.py
    ├── web.py          # Multi-threaded HTTP/1.1 server on port 80
    ├── webpage.html    # LAN control UI
    ├── index.js        # UI polling and control logic
    ├── style.css       # UI styling
    └── logo.png        # Legacy team asset (not currently linked in webpage.html)
```

> [!NOTE]
> The repository entry script is [mi69.py](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/firmware/mi69.py). MicroPico (`paulober.pico-w-go`) can run `mi69.py` directly, or you can create a 2-line `main.py` on the Pico W (`import mi69; mi69.main()`) for standalone power-on autostart.

## Configuration Before Flashing

Hardcoded Wi-Fi credentials were removed during the security audit. Before deploying to a Pico W:

1. Copy [config/secrets.example.py](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/firmware/config/secrets.example.py) to `firmware/config/secrets.py`.
2. Edit `WIFI_SSID` and `WIFI_PASSWORD` (WPA2 requires at least 8 characters).
3. `firmware/config/secrets.py` is listed in `.gitignore` and will not be committed.

## Concurrency & Runtime Architecture

- **Core 0 (`pico_runner` in `mi69.py`):**
  - `1 Hz` software clock tick driven by `Timer(-1)` flag `_update_tick_due` (increments `Time` in `web_data.json`; `machine.RTC()` is instantiated but not read/set as the time source).
  - Hard-IRQ button handler (`_button_irq` on `GP0`) with `60 ms` debounce and `3000 ms` long-press threshold using wrap-safe `ticks_diff()`.
  - State machine for Radio toggle (short press), Alarm snooze (short press while ringing), and Alarm stop/disarm (long press while ringing).
  - Rate-limited OLED refresh and JSON state persistence (`100 ms` read / `250 ms` write).
- **Core 1 (`WebServer.runner` in `web_connectivity/web.py`):**
  - Launches a Pico W Wi-Fi Access Point (`network.AP_IF`) and serves a blocking socket HTTP/1.1 server on TCP port `80` (LAN/AP-local only).
  - `_lock` serializes short-lived `web_data.json` read-modify-write operations; `_edit_lock` tracks browser Edit-mode state (`POST /lock` / `POST /unlock`) without blocking Core 0.

## HTTP Endpoints (`web_connectivity/web.py`)

| Method & Path | Purpose | Body / Response |
|---|---|---|
| `GET /`, `GET /webpage.html` | Serve control UI | `text/html` |
| `GET /style.css`, `GET /index.js` | Serve static UI assets | `text/css`, `application/javascript` |
| `GET /data` | Read current state JSON | `application/json` |
| `POST /update` | Replace state JSON on save | JSON object -> `UPDATED` |
| `POST /lock`, `POST /unlock` | Acquire/release UI edit-session lock | `LOCKED` / `423 Locked` / `UNLOCKED` |
| `POST /timeformat`, `POST /time_format` | Toggle 12h/24h (`use24Hour`) | `{"use24Hour": 0\|1}` |
| `POST /mute` | Set mute state | `{"mute": 0\|1}` |
| `POST /volume` | Set volume (`0`–`100`) | `{"volume": 0..100}` |
| `POST /set_local_time` | Set device clock (`Time`) | `{"localTime": "HH:MM:SS"}` |
| `POST /choice` | Select station preset (`1`–`3`) | `{"nowplaying": 1..3}` |

## Known Limitations

- **Rotary Encoders Not Driven:** PCB headers `J3`–`J5` (`GP1`–`GP3`, `GP5`–`GP7`, `GP26`–`GP28`) are wired in hardware, but current `mi69.py` only reads `SW1` (`GP0`).
- **Software Clock Drift:** Timekeeping relies on a `1000 ms` `Timer(-1)` tick rather than NTP sync or hardware crystal-calibrated `RTC` reads.
- **Alarm Frequency:** Triggering an alarm tunes to `100.1 MHz` at `100%` volume (fixed constant in `mi69.py`), independent of `freq1`–`freq3`.
- **Single-Client HTTP Loop:** `WebServer.runner` handles one socket sequentially with a `5.0 s` socket timeout.
