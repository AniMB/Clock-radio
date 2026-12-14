# Hardware & Firmware Interface Specification

All pin assignments, net names, bus parameters, and test points below are cross-checked directly against [hardware/clock_radio_rev3/pcb_schematics.kicad_sch](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/clock_radio_rev3/pcb_schematics.kicad_sch), [hardware/exports/clock_radio_rev3_netlist.net](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/exports/clock_radio_rev3_netlist.net), and [firmware/](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/firmware/).

> [!NOTE]
> In [hardware/clock_radio_rev3/pcb_schematics.kicad_sch](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/clock_radio_rev3/pcb_schematics.kicad_sch), the Raspberry Pi Pico is reference `U5`; in [pcb_schematics.kicad_pcb](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/clock_radio_rev3/pcb_schematics.kicad_pcb), it is `U1`. Pin numbers (`1`–`40`) and nets are identical.

## 1. Power Rails

| Net | Source | Nominal Voltage | Consumers / Decoupling | Notes |
|---|---|---|---|---|
| `+5V` | `U5.40` (`VBUS`, from Pico micro-USB) | `5.0 V` (USB) | `U3.6`, `U4.6` (`LM386` `V+`); decoupled by `C7` (`0.1 µF` SMD), `C12` (`0.1 µF` THT), `C8` (`0.1 µF` SMD), `C13` (`0.1 µF` THT) | No reverse-polarity or polyfuse on carrier; relies on USB host/supply protection |
| `/3V3` | `U5.36` (`3V3`, Pico onboard regulator) | `3.3 V` | `DISP1.2` (`VDD`), `U2.5` (`RDA5807M VDD`), `Rpullup1..2` (`2 kΩ` I2C), `R_Pullup1..7` (`10 kΩ` encoder & `/CS` pull-ups); `B.Cu` copper pour | Pico W onboard buck-boost max external draw ~300 mA per RP2040/Pico W datasheet |
| `GND` | `U5` pins `3, 8, 13, 18, 23, 28, 33, 38` | `0 V` | System return; `F.Cu` copper pour | `U5.33` (`AGND`) marked NC in schematic, `GND` pin 33 tied to `GND` |

## 2. Microcontroller Pin Mapping (`U5` / PCB `U1` — Raspberry Pi Pico W)

| Pico Pin | GPIO / Function | Schematic Net | Connected Hardware | Firmware Mapping & Status |
|---|---|---|---|---|
| `1` | `GP0` | `/SW1` | `SW1.1` (to `GND` on `SW1.2`) | `mi69.py`: `Pin(0, Pin.IN, Pin.PULL_UP)`, hard IRQ (`FALLING \| RISING`), **Active** |
| `2` | `GP1` | `/SW2` | `J4.4` (Encoder 1 push switch) | Not initialized in `mi69.py` (hardware ready) |
| `4` | `GP2` | `/ROT1B` | `J4.5` via `R5` (`10 kΩ`) + `R_Pullup1` (`10 kΩ`) + `C9` (`0.01 µF`) | Not initialized in `mi69.py` (hardware ready) |
| `5` | `GP3` | `/ROT1A` | `J4.1` via `R6` (`10 kΩ`) + `R_Pullup2` (`10 kΩ`) + `C10` (`0.01 µF`) | Not initialized in `mi69.py` (hardware ready) |
| `7` | `GP5` | `/SW4` | `J5.4` (Encoder 2 push switch) | Not initialized in `mi69.py` (hardware ready) |
| `9` | `GP6` | `/ROT2A` | `J5.5` via `R7` (`10 kΩ`) + `R_Pullup4` (`10 kΩ`) + `C2` (`0.01 µF`) | Not initialized in `mi69.py` (hardware ready) |
| `10` | `GP7` | `/ROT2B` | `J5.1` via `R8` (`10 kΩ`) + `R_Pullup5` (`10 kΩ`) + `C11` (`0.01 µF`) | Not initialized in `mi69.py` (hardware ready) |
| `19` | `GP14` (`I2C1 SDA`) | `/I2CTX` | `U2.1` (`SDIO`), `Rpullup2` (`2 kΩ` to `/3V3`), `TP4` | `radio.py`: `I2C(1, sda=Pin(14), scl=Pin(15), freq=200000)`, addr `0x10`, **Active** |
| `20` | `GP15` (`I2C1 SCL`) | `/I2CSCK` | `U2.2` (`SCLK`), `Rpullup1` (`2 kΩ` to `/3V3`), `TP5` | `radio.py`: `I2C(1, sda=Pin(14), scl=Pin(15), freq=200000)`, addr `0x10`, **Active** |
| `22` | `GP17` (`SPI0 CSn`) | `/CS` | `DISP1.7` (`CS`), `R_Pullup3` (`10 kΩ` to `/3V3`), `TP2` | `display.py`: `spi_cs = Pin(17)` (active-low CS), **Active** |
| `24` | `GP18` (`SPI0 SCK`) | `/SCK` | `DISP1.3` (`SCLK`), `TP1` | `display.py`: `spi_sck = Pin(18)`, `SPI(0)`, **Active** |
| `25` | `GP19` (`SPI0 TX`) | `/SDA` | `DISP1.4` (`SDA` / MOSI), `TP3` | `display.py`: `spi_sda = Pin(19)`, `SPI(0)`, **Active** |
| `26` | `GP20` | `/DC` | `DISP1.6` (`DC`) | `display.py`: `spi_dc = Pin(20)` (Data/Command), **Active** |
| `27` | `GP21` | `/RES` | `DISP1.5` (`RES`) | `display.py`: `spi_res = Pin(21)` (active-low Reset), **Active** |
| `31` | `GP26/ADC0` | `/SW3` | `J3.4` (Encoder 3 push switch) | Not initialized in `mi69.py` (hardware ready) |
| `32` | `GP27/ADC1` | `/ROT3B` | `J3.1` via `R10` (`10 kΩ`) + `R_Pullup6` (`10 kΩ`) + `C14` (`0.01 µF`) | Not initialized in `mi69.py` (hardware ready) |
| `34` | `GP28/ADC2` | `/ROT3A` | `J3.5` via `R9` (`10 kΩ`) + `R_Pullup7` (`10 kΩ`) + `C1` (`0.01 µF`) | Not initialized in `mi69.py` (hardware ready) |
| `6, 11, 12, 14–17, 21, 29, 30, 35, 37, 39` | Unused | `unconnected` | Marked `No Connect` in schematic | Unconnected |

## 3. Peripheral Bus Summary

### I2C Bus (`I2C1`)
- **Pins:** `GP14` (`SDA`), `GP15` (`SCL`)
- **Pull-ups:** `2 kΩ` (`Rpullup1`, `Rpullup2`) to `/3V3` (~`1.65 mA` sink current at `3.3 V`)
- **Bus Speed:** `200 kHz` configured in [libraries/radio.py](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/firmware/libraries/radio.py)
- **Devices:** `U2` (`RDA5807M`) at 7-bit sequential address **`0x10`** (no bus sharing or address conflicts)

### SPI Bus (`SPI0`)
- **Pins:** `GP18` (`SCK`), `GP19` (`MOSI`), `GP17` (`CS`, pulled high by `10 kΩ` `R_Pullup3`), `GP20` (`DC`), `GP21` (`RES`)
- **Bus Speed:** Initialized at `100 kHz` in `display.py`; `SSD1306_SPI` switches to `10 MHz` (`10 * 1024 * 1024 Hz`, mode 0 `polarity=0, phase=0`) on each `write_cmd` / `write_data`
- **Devices:** `DISP1` (`128×64` monochrome OLED; driver uses `0x02` SH1106-style column offset)

## 4. Audio & RF Interfaces

| Connector / Net | Pinout / Signal | Destination |
|---|---|---|
| `J2` (`1-pin` header) | Pin 1 -> `U2.10` (`FMIN`) | External FM wire antenna (`Antenna` silkscreen) |
| `J1` (`5-pin` off-board jack header) | `1: GND`, `2: /LOUT`, `3: /ROUT`, `4: /RSpeaker`, `5: /LSpeaker` | Panel-mount switched `3.5 mm` stereo headphone jack; speaker channels route through `R3`/`R4` -> `RV1`/`RV2` -> `C15`/`C16` -> `U3`/`U4` (`LM386`) |
| `LS1` (`2-pin` Phoenix terminal) | `1: C6-` (Left output), `2: GND` | Left speaker (`8 Ω` / `4 Ω` nominal) |
| `LS2` (`2-pin` Phoenix terminal) | `1: C3-` (Right output), `2: GND` | Right speaker (`8 Ω` / `4 Ω` nominal) |

## 5. Test Points (`TP1`–`TP19`)

| Ref | Schematic Net | Side | Function |
|---|---|---|---|
| `TP1` | `/SCK` | `F.Cu` | OLED SPI clock |
| `TP2` | `/CS` | `F.Cu` | OLED SPI chip select |
| `TP3` | `/SDA` | `F.Cu` | OLED SPI MOSI |
| `TP4` | `/I2CTX` | `B.Cu` | RDA5807M I2C SDA |
| `TP5` | `/I2CSCK` | `B.Cu` | RDA5807M I2C SCL |
| `TP6` | `Net-(C16-Pad1)` | `B.Cu` | Right pot `RV2` wiper (pre-`C16`) |
| `TP7` | `Net-(C15-Pad1)` | `B.Cu` | Left pot `RV1` wiper (pre-`C15`) |
| `TP8` | `Net-(C5-Pad1)` | `B.Cu` | Left `LM386` (`U3`) pin 5 output (pre-`C6`) |
| `TP9` | `Net-(C3-Pad1)` | `B.Cu` | Right `LM386` (`U4`) pin 5 output (pre-`C3`) |
| `TP10` | `/LOUT` | `B.Cu` | RDA5807M left audio output |
| `TP11` | `/ROUT` | `B.Cu` | RDA5807M right audio output |
| `TP12` | `Net-(R4-Pad2)` | `B.Cu` | Right pre-pot node (`R4` to `RV2.1`) |
| `TP13` | `Net-(R3-Pad1)` | `B.Cu` | Left pre-pot node (`R3` to `RV1.1`) |
| `TP14` | `Net-(J3-Pin_1)` | `F.Cu` | Encoder 3 pin 1 (`/ROT3B` pre-filter) |
| `TP15` | `Net-(J3-Pin_5)` | `F.Cu` | Encoder 3 pin 5 (`/ROT3A` pre-filter) |
| `TP16` | `Net-(J5-Pin_5)` | `F.Cu` | Encoder 2 pin 5 (`/ROT2A` pre-filter) |
| `TP17` | `Net-(J5-Pin_1)` | `F.Cu` | Encoder 2 pin 1 (`/ROT2B` pre-filter) |
| `TP18` | `Net-(J4-Pin_5)` | `F.Cu` | Encoder 1 pin 5 (`/ROT1B` pre-filter) |
| `TP19` | `Net-(J4-Pin_1)` | `F.Cu` | Encoder 1 pin 1 (`/ROT1A` pre-filter) |
