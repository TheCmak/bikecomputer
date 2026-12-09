# bikecomputer

DIY GPS bike computer: 3.7" e-ink touchscreen with front light, ANT+ and Bluetooth sensors, GPS logging, Wi-Fi sync to Strava/BroomWagon.

## Hardware

| Function | Part |
|---|---|
| MCU / ANT+ / BLE | nRF52840 (Raytac MDBT50Q-1MV2) + 32.768 kHz crystal |
| Wi-Fi sync | ESP32-C3-WROOM-02 (powered only for uploads) |
| GPS | u-blox MAX-M10S + Taoglas 18 mm patch |
| Display | Good Display GDEY037T03-FT21 (416x240, FT6336U touch, 9-LED front light) |
| Storage | W25N02KV 256 MB SPI NAND |
| Sensors | BMP581 barometer (bottom side, under vent), VEML7700 ambient light |
| Bell | PAM8904 piezo driver + PS1240 piezo |
| Charger | BQ25895 switching charger, 3 A (1C for Molicel P30B), USB-C (IP68 Amphenol 124019772112A) |
| Solar | BQ25504 boost/MPPT harvester for Xunzel MS2V5025 (JST-PH, bottom) |
| Battery | 1x 18650 (Molicel P30B) or pouch LiPo via JST-PH (fit one only), DW01A + FS8205A protection, MAX17048 fuel gauge |
| 3V3 rail | TPS63802 buck-boost, soft-latch long-press power button |

Board: 53 x 115 mm, 4-layer (JLCPCB). All bottom-terminated parts on the top (display) side so the board can be hand/hot-air assembled.

## Layout

- `mainboard-design.md` — design spec, outline, net list notes
- `bom-mainboard.csv`, `digikey-cart-mainboard.csv` — BOM (CAD pricing; many prices estimated)
- `kicad/bikecomp.kicad_pcb` — current board (rev 4, KiCad 10, routed, DRC: 0 unconnected / 0 electrical errors)
- `kicad/bikecomp_rev4_routed.kicad_pcb` — backup of the routed rev 4
- `kicad/fab/`, `kicad/bikecomp-fab.zip` — gerbers/drill/pos for rev 4
- `kicad/renders/` — top/bottom renders
- `kicad/tools/` — Python generators: `board_gen.py` (netlist + placement), `specctra.py` / `dsn_prep.py` (Freerouting round-trip), DRC fix-up scripts, `make_bom.py`

## Regenerating

KiCad 10 Python + Freerouting CLI (see CLAUDE.md for the full sequence incl. fix-up scripts):

```
python tools/board_gen.py
python tools/specctra.py bikecomp.kicad_pcb export bikecomp.dsn
python tools/dsn_prep.py bikecomp.dsn bikecomp_fr.dsn
freerouting-cli -de bikecomp_fr.dsn -do bikecomp.ses -mp 40
python tools/specctra.py bikecomp.kicad_pcb import bikecomp.ses
kicad-cli pcb drc --format json --severity-all -o drc_final.json bikecomp.kicad_pcb
```

## Status / to verify before fab

- Display 24-pin / 6-pin FPC pinouts and contact side
- GPS patch feed position, RF trace width for the JLC stack-up
- VEML7700 custom footprint pin-1 orientation
- BQ25504 resistor values (check with TI SLURAQ1 / SLUC484 calculators)
- Pouch-LiPo JST polarity (pin 1 = +)
- No traces/vias under BMP581 (autorouter not constrained)

Hardware only so far; firmware (Zephyr / nRF Connect SDK + ANT) not started.
