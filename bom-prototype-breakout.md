# Bike computer: prototype v1 BOM (breakout boards, wired directly, no breadboard)

Saved Dec 2, 2026. Prices CAD. "est." = USD converted at ~1.40 or not priced. Design only, nothing ordered.

Architecture: Feather nRF52840 (ANT+/BLE, GPS UART, display SPI, shared I2C) + XIAO ESP32-C3 powered only for Wi-Fi sync (UART to the nRF). GPS and Wi-Fi are not on at the same time. BroomWagon is not run on the device; rides sync as .fit over LAN, BroomWagon uploads to Strava/Garmin.

| Function | Part | Qty | Price | Buy |
|---|---|---|---|---|
| Main MCU (ANT+/BLE) | Adafruit Feather nRF52840 Express #4062 (price/stock NOT verified, ~$25 USD) | 1 | ~$35 est. | https://www.digikey.com/en/products/detail/adafruit-industries-llc/4062/9843410 / https://www.adafruit.com/product/4062 |
| (alt MCU, too few pins) | Seeed XIAO nRF52840 | 1 | $16.43 | https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/102010448/16652893 |
| Wi-Fi (sync only) | Seeed XIAO ESP32-C3 | 1 | $8.31 | https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991054/16652880 |
| GPS | Seeed L76K GNSS module for XIAO | 1 | $25.62 | https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/109100021/22469664 |
| Display | Good Display GDEY037T03-FT21 3.7" 416x240 UC8253, touch FT6336U + front light | 1 | ~$24 est. ($16.91 USD) | https://buy-lcd.com/products/gdey037t03-ft21 |
| Display adapter | Good Display ESP32-FTS02 (24p + 6p touch + 6p front light, 0.5 mm; DIP 0.47 ohm for UC) | 1 | ~$13 est. ($9.51 USD) | https://buy-lcd.com/products/esp32-fts02 |
| Display shipping | | | ~$20 est. | |
| Barometer | Adafruit BMP581 #6407 | 1 | ~$14 est. ($9.95 USD) | https://digikey.com/en/products/detail/adafruit-industries-llc/6407/27545880 |
| Light sensor | Adafruit VEML7700 #4162 (I2C 0x10; Digi-Key listing is Marketplace, order from Adafruit) | 1 | ~$7 est. ($4.95 USD) | https://adafruit.com/product/4162 |
| Bell driver | Adafruit STEMMA Piezo Driver Amp PAM8904 #5791 | 1 | ~$7 est. ($4.95 USD) | https://www.digikey.com/en/products/detail/adafruit-industries-llc/5791/21839791 |
| Bell piezo | TDK PS1240P02BT | 1 | $1.22 | https://www.digikey.ca/en/products/detail/tdk/PS1240P02BT/935924 |
| Fuel gauge | Adafruit MAX17048 #5580 | 1 | $8.84 | https://digikey.ca/en/products/result?keywords=1528-5580-ND |
| Power slider | Adafruit slide switch #805 | 1 | ~$1.35 est. ($0.95 USD) | https://digikey.com/en/products/detail/adafruit-industries-llc/805/26735538 |
| Battery | 1500-2000 mAh LiPo pouch, JST-PH (Adafruit cells have built-in protection; confirm on listing; not priced) | 1 | ~$17 est. | |
| (alt: 18650) | Keystone 1042 holder $8.90 + Adafruit 1781 2200 mAh cell (~$13 est., protection unconfirmed) | | | https://digikey.ca/en/products/detail/keystone-electronics/1042/2745668 |
| Wire, headers, perfboard | | | ~$10 est. | |

Per-unit total with LiPo: about $175 CAD (display shipping is per order).

## Power (estimates, not measured)
- Riding, front light off: ~33 mA at the cell (~120 mW): nRF52840 ANT+/BLE ~10 mA, L76K ~20 mA, e-ink ~2.5 mA avg, rest ~0.5 mA. ESP32-C3 off.
- Front light on: +up to 60 mA (use auto via VEML7700, or on-touch ~10 s timeout).
- 2000 mAh LiPo: ~60 h normal, ~20 h with front light at full.
- Measure with a Nordic PPK2 once built.

## Notes
- Panel operating range 0-50 C (fine: sub-zero riding is indoors).
- Touch does not work well with gloves/rain; consider 2 physical button footprints in the PCB.
- Feather charges at ~100 mA only.
- Feather vs XIAO nRF52840: XIAO has ~11 GPIO, need ~16 (SPI 6, I2C 2, touch INT/RST 2, GPS UART 2, ESP UART 2, piezo 1, front-light PWM 1).
- Phase 2 custom PCB BOM (chip-level) was drafted in chat: Raytac MDBT50Q-1MV2, ESP32-C3-MINI-1-N4X, MAX-M10S-00B + Taoglas GP.1575.18.4.A.02, BMP581, PAM8904EGPR, BQ24074RGTR, TPS63802DLAR, MAX17048G+T10, TPS22916 x3, USB4105-GF-A, USBLC6-2SC6, Hirose FH12 FPC 24p + 2x 6p.
