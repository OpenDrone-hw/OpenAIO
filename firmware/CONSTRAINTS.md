# OpenAIO: what the board asks of the firmware

Facts to know when building or flashing firmware. Problems to fix are [GitHub issues](https://github.com/OpenDrone-hw/OpenAIO/issues).

Netlist facts are from `kicad-cli sch export netlist` of `hardware/OpenAIO.kicad_sch` (2026-10-16). Firmware facts cite
upstream sources by file and line; those citations were not re-checked on 2026-10-16.

Upstream sources:
- **[BF]** betaflight/betaflight master `4dea42a9`.
- **[CFG]** betaflight/config `e1d87e7e`.
- **AM32** `50234143`.
- **ExpressLRS/targets** `42ed776a`.

Datasheet pages refer to the PDFs in `hardware/KiCad-Library/datasheet/`.

## I1: SBUS cannot run on a PIO UART

- The PIO UART refuses even parity: `serialUART_pio()` returns false for `SERIAL_PARITY_EVEN` ([BF `uart/uart_pio.c:275-277`]).
- SBUS always opens with `SERIAL_STOPBITS_2 | SERIAL_PARITY_EVEN` ([BF `rx/sbus.c:81-82,206-216`]).
- Workaround in `config.h`: `UART0_TX/RX_PIN = PA2/PA3` (hardware UART0 on its F11 AUX pins, supports 8E2 and pad
  inversion); the SH-6 pair GPIO0/1 is `PIOUART0` (8N1 MSP DisplayPort).
- Pad names are swapped against the firmware ports: J44/J45 (`PIOUART0_TX`, `PU0RX`) are Betaflight UART0; J49/J48
  and SH-6 pins 3/4 (`UART0_TX/RX`) are Betaflight PIOUART0.
- On this board J45 is the only endpoint of `/Pads/PU0RX`; SH-6 pin 6 is on `UART1_RX` (issue #51).

## I4: PIO OSD shifted about 22 px right by the sync comparator delay

- U11 TLV7031 out is `/OSD/OSD_SYNC` (GPIO16); IN+ = `/OSD/VID_DC`, IN- = GND. Propagation delay 3 us (TLV7031
  datasheet tPHL/tPLH).
- At 75 MHz the PIO delay is fixed in the program ([BF `osd/osd_tx.pio:19-20,42-44`], [BF `osd_pico.c:263`]); there is
  no horizontal offset setting.
- 3 us is about 22.5 px, about 2 columns of 12 px. Text still fits in active video with no margin against overscan.
  Comparator delay jitter shows as horizontal jitter.
- Workaround: keep OSD elements out of the rightmost column.

## I5: ESP32-C3 reset and strapping

- `ELRS_EN` (GPIO27) drives CHIP_EN through R115 1k; R114 10k to +3.3V and C84 1 uF hold it up; JP2 (solder jumper,
  normally open) pulls CHIP_EN to GND and forces ELRS off.
- GPIO9 (boot strap) has only R113 10k to +3.3V and TP9. The FC cannot enter ROM download mode by itself, so a blank
  or bricked C3 needs TP9 shorted to GND through a reset (`elrs.md`).

## I6: No USB VBUS detect

- USB1 A4/A9 `+5V_USB` goes only to D3. With no `USB_DETECT_PIN`, `usbCableIsInserted()` falls back to "VCP connected"
  ([BF `drivers/usb_io.c:56-70`]). All 30 GPIO are used.

## I7: Motor pad numbering

- U24 pins 12-14 are named 4A/4B/4C but carry `/1A /1B /1C` (ESC1, `MOTOR1`, GPIO25); pins 21-23 are named 1C/1B/1A and
  carry `/4x` (ESC4). ESC2 and ESC3 are crossed the same way (PINOUT.md).
- Set the Quad-X order at bring-up with the configurator motor reorder (`motor_output_reordering`, honoured by the PIO
  DShot driver [BF `dshot_pico.c:396-397,441-442`]).

## I8: No forward marking

- U8 BMI270 is on F.Cu rotated 180 degrees. `config.h` sets `GYRO_1_ALIGN CW180_DEG`, assuming forward is the SH-6
  edge. If forward is the other edge use `CW0_DEG`. Confirm in the configurator Setup tab.

## I9: J54 and J55 are the ELRS link

- J54 is `UART1_TX` (GPIO6, ESP32 U0RXD); J55 is `UART1_RX` (GPIO7, ESP32 U0TXD, push-pull). A device that drives J55
  fights the ESP32. They are ELRS service pads (`elrs.md`).

## I12: ESP32-C3 GPIO10 tied to GND

- U22.16 is on `GND`. `Generic C3 2400.json` does not use GPIO10.

## I13: BMI270 INT2 on a one-node net

- `/IMU/CLKIN` has only U8.9 (INT2). Betaflight's gyro CLKIN is used by the ICM426xx driver only. Harmless, but the
  name suggests a feature that does not exist.

## I15: Flash size

- RP2354A has 2 MB in package. Upstream defaults to `PICO_FLASH_SIZE_BYTES=8388608` / `MCU_FLASH_SIZE 8192` and
  `PRIMARY_FLASH_LENGTH = 4M`. `config.mk` (2048 KB) and `pico_flash_mem.ld` (2M, 16K font) override them.
- Not verified: the firmware image must fit 1968 KB; no build was run.

## I16: PIO budget

- By default the LED strip and the FB OSD share PIO2. The OSD program is 31 instructions and the WS2812 program is 4,
  which exceeds 32. `config.h` sets `PIO_LEDSTRIP_INDEX 1`: PIO1 holds PIOUART0 (2 SM) and the LED strip (1 SM).
- Do not assign PIOUART1: it would need 2 more SMs, 5 of 4.

## I17: AT32 NRST and VTref not on test pads

- TP1 to TP8 are PA13/PA14 per ESC only. Connect-under-reset is impossible; a plain SWD attach works because AM32
  never remaps PA13/PA14.

## I18: No SWD pads for the RP2354A

- U2 SWCLK (pin 24) and SWDIO (pin 25) are unconnected; the SWD test pads TP42/TP43 were removed and the footprint
  has no pad 24. Programming and recovery are by USB (BOOTSEL button U1, or the `bl` CLI command).
