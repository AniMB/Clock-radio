# Smart Clock Radio

**A custom PCB, embedded firmware and a wireless control interface — brought together in a single working prototype.**

University of Victoria · ECE 299 Engineering Design Project

I worked on a clock radio that could be controlled both through a physical button and a browser connected directly to the device over Wi-Fi. The project brought together electronics, embedded software and mechanical design, from schematic capture and PCB layout to the integration of the final prototype.

[Demo](#see-it-in-action) · [Hardware](#custom-pcb) · [My contributions](#my-contributions) · [Project files](#explore-the-project)

## See it in action

<p align="center">
  <a href="docs/verification/testing-video.mp4"><img src="images/demo-preview.gif" width="640" alt="Recorded demonstration of the clock radio browser controls and physical prototype"></a>
</p>

<p align="center"><em>Actual prototype demonstration (11-second looping preview).</em><br>
<a href="docs/verification/testing-video.mp4"><strong>Watch the full 43-second demonstration</strong></a></p>

The radio combines an OLED clock, configurable alarms and snooze, FM radio presets, stereo audio and a local web interface for adjusting settings. No cloud service is required for local control.

## Custom PCB

I designed the schematics and PCB layout in KiCad, integrating a Raspberry Pi Pico W, FM tuner, display interfaces, stereo audio amplifiers and power distribution onto a **100 × 100 mm, two-layer board**.

| Top-side PCB | Bottom-side PCB |
| :---: | :---: |
| <img src="images/pcb_top_render.png" width="460" alt="KiCad top-side PCB render"> | <img src="images/pcb_bottom_render.png" width="460" alt="KiCad bottom-side PCB render"> |

<p align="center"><em>KiCad renders of the custom board.</em></p>

The layout includes dedicated test points for debugging, mounting provisions for the enclosure, and both headphone and speaker audio paths.

[View the circuit schematic (PDF)](hardware/exports/clock_radio_rev3_schematic.pdf) · [Explore the KiCad files](hardware/clock_radio_rev3/) · [View the bill of materials](hardware/exports/clock_radio_rev3_bom.csv)

<!-- PHOTO SLOT: Add your own photographs to images/assembled-pcb.jpg and images/final-prototype.jpg. Then uncomment the next section by removing its surrounding HTML comment markers. Do not publish placeholder or broken image links. -->
<!--
### From design to hardware

| Assembled PCB | Final prototype |
| :---: | :---: |
| <img src="images/assembled-pcb.jpg" width="460" alt="Photograph of the assembled PCB"> | <img src="images/final-prototype.jpg" width="460" alt="Photograph of the clock radio in its enclosure"> |
-->

## Wireless control interface

<p align="center">
  <img src="images/web-interface.png" width="760" alt="Clock radio web dashboard with clock, timezone, alarm, volume and FM radio controls">
</p>

<p align="center"><em>Offline screenshot rendered from the project's actual HTML, CSS and JavaScript using its saved example settings.</em></p>

The Pico W hosts its own Wi-Fi access point and web server. A user can connect from a phone or computer to adjust the clock, alarm, radio presets and volume. The MicroPython firmware handles the physical controls and connected peripherals alongside the browser interface.

## My contributions

- **Electrical design:** Schematic capture, component integration and two-layer PCB layout in KiCad, including the FM receiver, analogue audio circuitry and debugging provisions.
- **Embedded firmware:** Modular MicroPython code for peripheral communication, clock and alarm logic, interrupt-driven button handling and concurrent web-server operation.
- **System integration:** Interfacing the OLED display and FM receiver with the Pico W, integrating the browser controls with embedded state, and supporting prototype bring-up.
- **Mechanical collaboration:** Worked with the teammate responsible for the SolidWorks enclosure to coordinate PCB mounting, component placement and hardware fit.

This was a team project; the enclosure design was my teammate's contribution, not my own.

## Technology

| Hardware | Software | Design & integration |
| --- | --- | --- |
| Raspberry Pi Pico W (RP2040) | MicroPython | KiCad |
| RDA5807M FM tuner | HTML, CSS, JavaScript | SolidWorks (teammate) |
| OLED display, dual LM386 amplifiers | Local HTTP/JSON interface | GPIO, I²C and SPI |

## Explore the project

| Resource | What you'll find |
| --- | --- |
| [Hardware](hardware/README.md) | KiCad design, schematics, PCB and manufacturing files |
| [Firmware](firmware/README.md) | Source code, peripheral drivers and deployment instructions |
| [Interfaces](docs/interfaces.md) | Pin assignments and hardware–software connections |
| [Engineering review](docs/verification/review.md) | Verification findings, known limitations and next steps |

**Project status:** University engineering prototype. The eight existing host-side firmware tests pass; the engineering review documents outstanding firmware and PCB verification issues. Full on-device validation and a fresh KiCad ERC/DRC sign-off are still pending.

[License](LICENSE)
