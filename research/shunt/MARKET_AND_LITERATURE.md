# OpenAIO current sensing: discrete shunt, not PCB copper

Conclusion: keep a discrete metal-alloy shunt with Kelvin taps. Do not replace
it with a Kelvin-sensed PCB copper section.

## Why

- Market: no commercial AIO or 4-in-1 ESC whose sense element could be seen in
  photos (22 of 34 AIOs, 13 of 20 ESCs, 5 of 5 documented open designs) uses
  copper sensing; all use a discrete shunt.
- Copper TCR is about 0.39 %/°C: resistance rises about 26% from 30 to 100 °C,
  a range an AIO crosses every flight.
- Stock Betaflight (`ibata_scale`, `ibata_offset`) and AM32
  (`MILLIVOLT_PER_AMP`, `CURRENT_OFFSET`) are linear with no temperature term,
  so compensation would have to be analog (NTC network or a dedicated IC).
- Copper thickness varies by tens of percent between fab lots (IPC-4562 sets a
  minimum only), so copper sensing needs per-board calibration that does not
  carry across orders. The best published compensated results are about 1-4%:
  [TI SBOA533A](https://ti.com/lit/pdf/sboa533),
  [Renesas AN-CM-394](https://www.renesas.com/en/document/apn/cm-394-current-sensing-cu-trace),
  ams AS8510 reference design.

## Layout and value

- Put the Kelvin taps at the inner pad edges with no plane copper between them:
  0.5 mm of 1 oz copper between the taps adds about 25% of 0.2 mOhm.
- For lower loss or more headroom: 0.1 mOhm as 2x 0.2 mOhm 2512 in parallel
  (as on OpenESC-30x30), with INA186A4 (200 V/V) to keep 20 mV/A.
- Verify with one bench calibration at a known current and two board
  temperatures. At 0.1 mOhm, trim the INA186 offset (about 0.5 A) with
  `ibata_offset`.
