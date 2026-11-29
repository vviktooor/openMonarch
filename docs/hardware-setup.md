# Hardware setup: UART console and SPI reading

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/hardware-setup.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. How we connected everything to the single-bay WD My Cloud Home board, step by step, for anyone who wants
to try it. Tested on one unit (PASS there, NOT VERIFIED anywhere else). Background: [technical guide](technical-guide.md).

![All the hardware used in this project, numbered](images/hardware-setup.jpg)

## What you need

| # | Item | What it is for |
|---|---|---|
| 1 | Waveshare USB TO TTL adapter (any USB-UART adapter that can do **3.3 V** works) | serial console of the board |
| 2 | Its dupont lead (female ends) | adapter ↔ header J2 on the board |
| 3 | USB stick, FAT32 | USB rescue boot (optional) |
| 4 | CH341A programmer (black version) with the green SOIC-8 adapter in its ZIF socket | reading the SPI flash |
| 5 | SOIC-8 test clip with an 8-wire ribbon | clipping onto the SPI chip without soldering |
| 6 | SPI NOR chip GigaDevice GD25Q80 (8 legs, next to the heatsink) | holds the bootloader |
| 7 | Header J2 (4 pins, labelled GND, RX, TX on the board) | the UART console |

Also: the original power supply, a Windows or Linux PC, and a terminal program (PuTTY or Tera Term).

## Safety first

- **Unplug the power supply before you connect or disconnect anything.** Take the disk out while you experiment.
- Never connect a **5 V** signal to the board. The SoC runs at 3.3 V. That is why the CH341A is **not** used as a
  serial adapter here: its UART pins measured about 5 V.
- Do not connect the VCC wire of the USB adapter to the board. The board is powered only by its own power supply.
- Reading is safe. Writing to the SPI chip can brick the board: this guide only reads.

## Opening the case

We opened the enclosure following this disassembly video:
[WD My Cloud Home teardown on YouTube](https://www.youtube.com/watch?v=2s4O0jLNxMQ).
Work slowly with plastic tools; the clips break easily. Take the disk out before you touch the board.

## UART console with the USB TO TTL adapter

1. **Voltage selector:** on the top edge of the adapter there is a selector marked `5V | 3V3` (label VCC).
   Set it to **3V3** and double-check the printed label before you plug it in.
2. **Wires on the adapter:** the adapter's lead has two lines of wires. Use the **upper line**, the one for
   **RXD, TXD, GND, VCC**, not the lower line (RTS, CTS, GND, 5V). Only RXD, TXD and GND go to the board.
3. **Lead on the board (J2, number 7 in the photo):** cross RX and TX:

   | Adapter | Board J2 |
   |---|---|
   | TXD | RX |
   | RXD | TX |
   | GND | GND |
   | VCC | not connected |

4. Plug the adapter into the PC. Windows shows it as a COM port in Device Manager (ours was `COM6`).
5. Open PuTTY or Tera Term: Serial, that COM port, **115200** baud, **8N1**, no flow control.
6. Plug the power supply into the NAS. Boot messages appear at once (`U-Boot`, `Realtek`…).
   Garbage characters mean a wrong speed; nothing at all usually means RX and TX are not crossed.

Tera Term is the better choice if you later want to send files over the console (YMODEM); PuTTY cannot.

## Reading the SPI flash with the CH341A

1. **Programmer jumper:** on the CH341A set the jumper on pins **1–2** (programming mode). Pins 2–3 are UART mode, which
   is 5 V: never use that on this board.
2. **Clip into the programmer:** the ribbon of the SOIC-8 clip ends in the green adapter. Put that adapter into the
   ZIF socket in the position marked **25xx** (SPI chips, the end next to the lever, not 24xx) and close the lever. Pin 1 of the adapter must match pin 1
   marked on the programmer silkscreen; the red (or coloured) wire of the ribbon is pin 1. See number 4 in the photo.
3. **Find the chip:** the 8-leg chip GD25Q80 next to the heatsink (number 6). Pin 1 is marked with a small dot or
   notch on the chip.
4. **Power off the board completely** (power supply unplugged, disk out). The CH341A powers the chip with 3.3 V itself.
5. **Clip on:** put the clip on the chip with the red wire on pin 1. Press it straight down until all 8 contacts sit on
   the legs. The GD25Q80 is a 3.3 V chip, so the 1.8 V adapter is not needed.
6. **Driver (Windows):** with Zadig install the WinUSB driver for the device `1A86:5512`.
7. **Read three times** and compare (flashrom 1.8 or newer):
   ```bash
   flashrom -p ch341a_spi                      # detect: must say GD25Q80(B), 1024 kB
   flashrom -p ch341a_spi -r spi-1.bin
   flashrom -p ch341a_spi -r spi-2.bin
   flashrom -p ch341a_spi -r spi-3.bin
   sha256sum spi-*.bin                         # all three must be identical
   ```
8. Keep the dumps **outside Git and private**: they contain the serial number, the MAC address and a `Security_Code`.
   Analyse them offline with `tools/spi_map.py` and `tools/spi_deep.py`.

## USB rescue stick

- The first U-Boot loads `sata.uImage`, `rescue.sata.dtb` and `rescue.root.sata.cpio.gz_pad.img` from a FAT32 stick
  when you **hold RESET while plugging in the power supply**. Watch the UART console to see it happen.
- The full working recipe (including the manual boot commands) is in the
  [Debian install report](../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md).

## Troubleshooting

| Symptom | Fix |
|---|---|
| No COM port | other USB port or cable; install the adapter driver |
| Garbage on the console | speed must be 115200 8N1 |
| Nothing on the console | swap RX and TX; check GND; is the board powered? |
| flashrom finds no chip | clip not seated (press again, check pin 1), jumper not on 1–2, WinUSB driver missing |
| Three reads differ | reseat the clip and read again; never write anything based on reads that differ |

## Next steps

- Install Debian: [deployment guide](deployment.md).
- Daily use of the NAS: [user guide](user-guide.md).
