# Hardware Design (`clock_radio_rev3`)

This directory contains the KiCad hardware source, custom project libraries, fabrication Gerbers, and exported manufacturing/review outputs for the **ECE 299 Smart Clock Radio** prototype.

## Directory Layout

| Path | Description | Status |
|---|---|---|
| [clock_radio_rev3/](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/clock_radio_rev3/) | Authoritative routed KiCad 9.0.3 design (`pcb_schematics.kicad_pro/.kicad_sch/.kicad_pcb`), project-local library tables, and `gerberfiles_007/` submitted to JLCPCB on 2025-07-08 | **Active / As-Built Reference** |
| [ECE Kicad Libraries/](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/ECE%20Kicad%20Libraries/) | Custom university symbol library (`ECE.kicad_sym`), footprints (`ECE.pretty/`), and 3D models (`ECE.3D/`) | **Active Library** |
| [legacy_rev3_unrouted/](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/legacy_rev3_unrouted/) | Earlier KiCad 7 unrouted schematic/PCB snapshot (`Segments: 0, Vias: 0`) preserved for revision history | **Reference Only** |
| [exports/](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/exports/) | Exported schematic PDF, grouped BOM CSV, and KiCad S-expression netlist | **Generated Exports** |

## Board Summary (`clock_radio_rev3`)

- **KiCad Version:** `9.0.3` (`kicad_sch` version `20250114`, `kicad_pcb` version `20241229`)
- **Board Dimensions:** `100.00 mm × 100.00 mm` (`Edge.Cuts` rectangle `(95.0, 43.26)` to `(195.0, 143.26)`), `1.6 mm` FR-4, 2 copper layers (`F.Cu`, `B.Cu`)
- **Copper & Routing:** `332` trace segments (`0.25 mm` signal, `0.762 mm` power/audio), `13` vias (`0.8 mm` pad / `0.4 mm` drill), `GND` pour on `F.Cu`, `/3V3` pour on `B.Cu` with antenna keepout zone beneath the Pico W PCB antenna edge
- **Mounting Interface:** 4× `M3` (`3.2 mm`) mounting holes (`H1`–`H4`) inset `5.0 mm` from board corners (`90.0 mm × 90.0 mm` pitch)

## Functional Subsystems

1. **MCU & Power Entry (`U5` / PCB `U1`):** Raspberry Pi Pico W (`40-pin` THT header) powered via its micro-USB `VBUS` (`+5V` net), supplying onboard regulated `3.3 V` (`/3V3` net, pin 36) to logic, display, and tuner.
2. **OLED Display (`DISP1`):** `1.3"` SPI OLED module (`7-pin` header near the right edge of the PCB so the display panel overhangs toward the enclosure front/side) on `SPI0` (`GP17`–`GP21`) with `10 kΩ` `/CS` pull-up (`R_Pullup3`).
3. **FM Radio Tuner (`U2`):** `RDA5807M` breakout module (`I2C1` on `GP14`/`GP15` with `2 kΩ` pull-ups `Rpullup1`, `Rpullup2`) and `J2` single-pin FM antenna tap (`FMIN`).
4. **Stereo Audio Switching & Dual Power Amplifiers (`J1`, `U3`, `U4`, `LS1`, `LS2`):**
   - `J1` (`5-pin` header for off-board switched `3.5 mm` stereo jack) passes `RDA5807M` `LOUT`/`ROUT` directly to headphones or, when unplugged, routes through switch contacts to two `LM386` (`U3`, `U4`) channels powered from `+5V`.
   - Each `LM386` channel includes a `10 kΩ` input series resistor (`R3`/`R4`), `10 kΩ` external volume pot header (`RV1`/`RV2`), `470 µF` input coupling cap (`C15`/`C16`), `0.1 µF` THT + `0.1 µF` SMD `+5V` decoupling (`C7/C12`, `C8/C13`), `0.05 µF + 10 Ω` Zobel network (`C4/R1`, `C5/R2`), and `470 µF` output coupling cap (`C3`, `C6`) to speaker screw terminals (`LS2`, `LS1`).
5. **Physical Controls (`SW1`, `J3`–`J5`):**
   - `SW1`: `2-pin` pushbutton header on `GP0` (internal Pico pull-up; active in firmware).
   - `J3`–`J5`: Three `5-pin` rotary-encoder + push-switch headers with hardware `10 kΩ` pull-ups, `10 kΩ` series resistors, and `0.01 µF` RC debounce capacitors on A/B channels (populated on PCB for future/optional encoder firmware; not driven by current `mi69.py`).
6. **Debug Access (`TP1`–`TP19`):** 19 Keystone miniature test points on SPI, I2C, audio pre-amp/post-amp, and encoder signals.

## Reproducibility & Known As-Built Notes

- **Opening in KiCad:** Open [pcb_schematics.kicad_pro](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/clock_radio_rev3/pcb_schematics.kicad_pro) in KiCad 9.0+. Project-local [sym-lib-table](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/clock_radio_rev3/sym-lib-table) and [fp-lib-table](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/hardware/clock_radio_rev3/fp-lib-table) map the custom `ECE` library via `${KIPRJMOD}/../ECE Kicad Libraries/...`. Standard KiCad 9 libraries (`Device`, `power`, `Resistor_THT`, etc.) must be present in your global KiCad 9 configuration.
- **Missing External Footprint Library (`LM386N_4`):** `U3` and `U4` reference `LM386N_4:DIP794W45P254L1016H508Q8`. The footprint geometry is embedded inside `pcb_schematics.kicad_pcb`, so layout, rendering, and Gerber generation work, though DRC warns that the external `LM386N_4` `.pretty` library is not in the table.
- **Post-Gerber Schematic-Only Edits (Parity Mismatch):** After `gerberfiles_007/` was generated on 2025-07-08, commits `3413e21` and `68cf253` updated the schematic only: `U1` was replaced with `U5` (`ECE:RPi_Pico_TH`), `R5/R6/R9/R10` were corrected from `10 Ω` to `10 kΩ`, and `R3/R4` were normalized from `10 k` to `10kΩ`. Those edits were intentionally **not** back-annotated to the as-submitted `.kicad_pcb` or Gerbers, producing 8 parity warnings in `kicad-cli pcb drc --schematic-parity`. Always assemble `R5, R6, R9, R10` with **`10 kΩ`** (per schematic/BOM), not `10 Ω`.
- **DRC Rule Configuration:** The committed `.kicad_pro` sets several board minimum rules (`min_clearance`, `min_track_width`, `min_copper_edge_clearance`) to `0.0`. An independent check in scratch with 2-layer fabrication rules (`0.15 mm` trace/space, `0.3 mm` edge clearance) passed with `0` errors; see [docs/engineering-audit.md](file:///d:/Animish%20Murthy/Closet/Document/UVIC/25%20summer%20semester/ECE%20299/Clock-radio/docs/engineering-audit.md).
