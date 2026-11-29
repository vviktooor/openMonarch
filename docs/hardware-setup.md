# Hardware setup: UART console and SPI flash reading

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/hardware-setup.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Step by step: how we wired the bench for this project, written for someone doing it for the first time.
Two separate jobs, **never at the same time**:

- **A. UART console**: watch (and type into) the boot of the running board.
- **B. SPI flash read**: copy the bootloader chip with a CH341A programmer, board **unpowered**.

![Bench setup with numbered parts](images/bench-setup.jpg)

| # | Part | What it is for |
|---|---|---|
| 1 | Waveshare USB TO TTL adapter, **switch on 3V3** | UART console on the PC (COM port) |
| 2 | Header **J2** on the board (GND, RX, TX) | the board's serial console |
| 3 | SPI NOR chip (SOIC-8, GigaDevice GD25Q80, next to J8) | holds the bootloaders (1 MiB) |
| 4 | SOIC-8 test clip with an 8-wire ribbon | grabs the chip without soldering |
| 5 | CH341A programmer (black version), jumper on **1–2** | reads the chip over USB |
| 6 | Green adapter board in the **25xx** part of the ZIF socket | connects the ribbon to the programmer |
| 7 | USB stick (FAT32) | rescue boot, see the [install report](../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md) |

## Before you start

- **Getting the board out of the case:** we followed this video guide to open the enclosure:
  [WD My Cloud Home disassembly (YouTube)](https://www.youtube.com/watch?v=2s4O0jLNxMQ).
  Third-party video, not part of this project.
- Take the disk out and unplug the power supply before connecting anything.
- The board runs at **3.3 V logic**. 5 V on a data pin can kill the SoC.
- **Never connect any VCC/5V/3.3V pin of an adapter to the board.** Only GND and data lines.
- You need: the parts above, female-female jumper wires, a Windows or Linux PC.

## A. UART console (Waveshare USB TO TTL)

1. **Set the adapter to 3.3 V.** Slide the small `5V / 3V3` switch on top of the adapter to **3V3**.
   It sets the signal level of TXD/RXD. On `5V` you would feed 5 V into the board.
2. **Use the upper row of the cable connector.** The adapter's cable plug has two rows of pins. The **upper row**
   carries `RXD`, `TXD`, `GND`, `VCC` (see the pin diagram printed on the adapter); that is the one we used.
   The lower row (`RTS`, `CTS`, `GND`, `5V`) is not needed here. Check against the printed labels before plugging in.
3. **Wire three lines only**, crossed (one side's transmit goes to the other side's receive):

   | Waveshare adapter | Board header J2 |
   |---|---|
   | GND | GND |
   | TXD | RX |
   | RXD | TX |
   | VCC (red) | **not connected** |

   The labels `GND`, `RX`, `TX` are printed next to J2 on the board. Check the colour of each adapter wire against
   the label on the adapter or its manual; do not trust colours alone.
4. Plug the adapter into USB. Windows shows a new COM port (ours was `COM6`) in Device Manager.
5. Open a terminal (PuTTY or Tera Term): **Serial, the COM port, 115200, 8 data bits, no parity, 1 stop bit, no flow control**.
   Turn logging to a file on.
6. Plug in the board's power supply. Boot text appears at once (`fsbl_main…`, `U-Boot…`, then the kernel).
   - Garbage characters: wrong speed (must be 115200).
   - Nothing at all: TX and RX swapped, or GND missing.
7. To only watch, nothing more is needed. To type (for example `loady` in U-Boot), the TXD→RX wire must be connected.

> Why not the CH341A for UART? It has a UART mode (jumper 2–3), but its TXD and RXD sit at about **5 V**
> (we measured it). That is too much for the board. Use a real 3.3 V adapter.

## B. SPI flash read (CH341A + clip)

Board **unpowered**, disk out, UART adapter unplugged. The programmer powers the chip by itself.

1. **Jumper on the CH341A: pins 1–2** (programming/SPI mode). Position 2–3 is the UART (TTL) mode and will not work here.
   In SPI mode Windows sees the device as USB ID `1A86:5512`; in UART mode it is `1A86:5523` with a COM port.
2. **Ribbon to the green adapter.** The red stripe on the ribbon is **pin 1**. Plug the 2×4 connector into the green
   adapter so the red stripe is at pin 1 printed on the adapter.
3. **Green adapter into the ZIF socket.** Lift the lever, put the adapter into the **25xx** part of the socket
   (the 8 positions marked `25xx`, at the lever end; the other part is `24xx` for I²C EEPROMs, not this chip),
   pin 1 as printed on the programmer, then close the lever. The photo shows the correct position (6).
4. **Clip on the chip.** Find pin 1 on the SOIC-8 chip (3): a small dot or notch in one corner. The red wire of the
   clip goes to pin 1. Press the clip straight down so all 8 contacts sit on the legs. Do not power the board.
5. **Driver (Windows, once).** flashrom needs WinUSB: in Zadig choose the device `1A86:5512` and install WinUSB.
   (On Linux nothing is needed.) flashrom on Windows: MSYS2 package `flashrom`.
6. **Probe, then read three times and compare:**
   ```bash
   flashrom -p ch341a_spi                      # must report: GigaDevice "GD25Q80(B)" (1024 kB)
   flashrom -p ch341a_spi -r spi-1.bin
   flashrom -p ch341a_spi -r spi-2.bin
   flashrom -p ch341a_spi -r spi-3.bin
   sha256sum spi-*.bin                         # all three hashes must be identical
   ```
   - "No EEPROM/flash device found": the clip is crooked or pin 1 is reversed. Reseat it and probe again.
   - Different hashes: bad contact. Reseat the clip and read again.
7. Keep the dumps **outside Git and private**: they contain the unit's MAC address, serial number and security code.
   Never run `flashrom -w` (write) unless you are restoring your own verified dump.

## What we found this way

The read, the region map and the UART logs are in the [research log](research-log.md) and in `logs/`. The facts table,
with status for each point, is in the [inventory](inventory.md).
