# Bike computer main board – design spec v0.1

Status: pre-schematic spec (Dec 2026). Not yet captured in KiCad. Items marked **VERIFY** must be checked against the named datasheet/drawing before layout.

## 1. Mechanical envelope

Front view, origin = top-left corner of the display, x → right, y → down, mm.

| Item | Extent |
|---|---|
| Display GDEY037T03-FT21 (portrait) | x 0–53, y 0–95 (user-measured; GD drawing says 92.99 × 53.00) |
| PCB (rev B outline) | **Rectangle x 0–53, y 0–115** (lollipop was only the minimum; rectangle chosen because all three display FPCs exit the bottom edge) |
| Display FPCs (from GD drawing) | 24-pin (12.5 mm wide, 0.5 mm pitch) exits bottom edge, tail ≈10.15 mm; two 6-pin tails (0.5 mm pitch, 3.5 mm wide), one long (≈25/55 mm) on the left, one ≈10 mm on the right with steel stiffener. Connectors go in the band y ≈ 90–105, under where the tails land. **VERIFY** exact x positions from the drawing. |
| Front light (from GD drawing) | 9 LEDs in parallel, 2 nets only (A, K). VF 2.5–3.1 V, IF 60 mA typ (total). |
| 18650 cell (bottom side, along stem axis) | Ø18.6 × 65.2, ≈ x 17–36, y 8–74; contacts in the printed housing, wired to BAT+/BAT− pads |
| Max width | 53 mm (never wider than the display) |

Sides:
- **Top side** (faces display + buttons): *every* bottom-terminated part (module, QFN, DFN, LGA, chip inductors) so the board can be hot-air assembled in one pass.
- **Bottom side** (faces cell): only leaded/visible-joint parts: USB-C, piezo, SWD header, battery pads, breakout modules (castellated).

Stack height estimate: display 2.1 + top-side gap 3.0 + PCB 1.0–1.6 + cell 18.6 → ≈ 25–26 mm before housing walls.
(Alternative worth considering: cell *beside* the narrow stem, in the PCB plane, saves ~4–5 mm thickness. Needs stem ≤ 17 mm and the cell on one side.)

PCB: 4-layer (GND plane under modules and GPS), 1.0 mm or 1.6 mm, ENIG (flat pads for QFN/LGA).

## 2. Block placement (proposal)

**Top side, exposed strip (y 95–115, visible below display):**
- 3 × PTS526 buttons (left/centre), VEML7700 under a clear window (centre, away from front-light edge).
- MDBT50Q antenna at the **bottom-right corner**, antenna end overhanging/at the board edge, no copper on any layer under the antenna (Raytac §2.3 keep-out). Keep buttons/metal ≥ 5 mm away.

**Top side, behind display (y 70–95):** BQ24074 + DW01A/FS8205A protection, TPS63802 + inductor, MAX17048, PAM8904E, BMP581 (at the edge nearest the IP68 vent), TPS22918 load switches, 32.768 kHz crystal (≤ 5 mm from module XL1/XL2).
Max component height under the display: ~2.2 mm (module). Leave ≥ 3 mm air gap; nothing may press on the panel.

**Top side, stem (y 5–70):** 24-pin FPC connector (the "D" in the sketch) + 2 × 6-pin FPC (touch, front light) + e-ink booster circuit right next to the 24-pin connector. **VERIFY** FPC tail exit positions on the GDEY037T03-FT21 drawing before fixing connector locations.

**Bottom side:** USB-C at bottom edge (centre), slide switch on the right edge of the block (side-actuated), piezo, SWD 2×5 1.27 mm header, BAT+/BAT− pads at the cell ends, XIAO ESP32-C3 + L76K GNSS modules beside the cell (x 0–17 / 36–53, below y 79).

**GPS antenna:** must face the sky with no copper, cell or display backplane above it. Do **not** mount the L76K antenna on the bottom side facing the ground. Use the external patch on a short U.FL lead at the top or bottom end of the housing (**VERIFY** L76K antenna arrangement).

## 3. Power architecture

```
USB-C VBUS ─ USBLC6 ─┬─ BQ24074 IN ── OUT = VSYS ──┬─ TPS63802 (EN ← slide switch) ─ 3V3 rail
                     └─ nRF VBUS (USB)              │
                                                    └─ (VSYS also feeds nothing else)
18650 ─ DW01A + FS8205A ─ BAT ─┬─ BQ24074 BAT
                               └─ MAX17048 VDD (always powered, 3 µA hibernate)
3V3 rail ─┬─ nRF52840 module VDD (=VDDH, REG0 bypassed, Raytac ref 8.3)
          ├─ BMP581, VEML7700, PAM8904E, I2C pull-ups, e-ink VCI/VDDIO + booster
          ├─ TPS22918 #1 → GPS (L76K)          (nRF GPIO enable)
          ├─ TPS22918 #2 → XIAO ESP32-C3 (3V3) (nRF GPIO enable, sync mode only)
          └─ Front light LED+ (low-side N-FET PWM)
```

- **Slide switch drives TPS63802 EN** (signal only, µA): ON = EN to VSYS, OFF = EN to GND (+1 MΩ pull-down). Charging still works with the switch OFF because the BQ24074 is upstream. Off-state drain ≈ BQ24074 battery leakage + MAX17048 hibernate + DW01A ≈ low single-digit µA (**VERIFY** BQ24074 battery-only quiescent).
- Fast charge **≈0.9 A** (RISET = 1.00 kΩ, KISET 890 AΩ). Input limit ≈1.46 A (RILIM = 1.10 kΩ, KILIM 1610 AΩ, EN2=1/EN1=0). Full charge of 3 Ah ≈ 3.5–4 h.
- Cell is unprotected (Sanyo UR18650VAT) → DW01A + FS8205A on board.

## 4. Circuit details per block

### 4.1 Charger – TI BQ24074RGTR (VQFN-16 3×3)
Pins (datasheet Table 7-1, '74 column): 1 TS, 2/3 BAT, 4 CE, 5 EN2, 6 EN1, 7 PGOOD, 8 VSS, 9 CHG, 10/11 OUT, 12 ILIM, 13 IN, 14 TMR, 15 ITERM, 16 ISET, EP→VSS.
- IN: 4.7 µF/25 V to GND. BAT: 10 µF/10 V. OUT: 10 µF/10 V (+ TPS63802 CIN nearby).
- ISET 1.00 kΩ 1 % → GND. ILIM 1.10 kΩ 1 % → GND. ITERM open (10 % default). TMR open (default safety timers).
- CE → GND (charge enabled). EN1 → GND, EN2 → IN (ILIM-resistor mode when USB present).
- TS: 10 kΩ to GND (no NTC in cell). Option: 10 kΩ NTC (Vishay curve 2 type) glued to the cell, wired to TS, for 0–50 °C charge window. Pads for both.
- CHG, PGOOD: 100 kΩ pull-ups to 3V3 → nRF GPIOs (also usable with an LED + 1 kΩ).

### 4.2 Cell protection – DW01A + FS8205A (LCSC, China)
Standard DW01A application: VCC via 100 Ω with 0.1 µF to GND, CS via 1 kΩ (some refs 2 kΩ) to the FET pair source, OD/OC to FS8205A gates. **VERIFY** values against the DW01A datasheet application circuit when capturing.

### 4.3 3.3 V rail – TI TPS63802DLAR (VSON-10 3×2)
Pins: 1 EN, 2 MODE, 3 AGND, 4 FB, 5 PG, 6 VOUT, 7 L2, 8 GND, 9 L1, 10 VIN.
- L = 0.47 µH Murata DFE201612E-R47M (4.5 A, 2016). CIN 10 µF/6.3 V 0603. COUT 2 × 22 µF/6.3 V 0603 (DS minimum 1 × 22 µF; second one for ESP32 Wi-Fi bursts) + 47 µF at the ESP32 header.
- FB: R1 511 kΩ (VOUT–FB), R2 91 kΩ (FB–GND) → 3.31 V (DS Table 10-5).
- MODE → GND (power-save, best light-load efficiency). PG → nRF GPIO with 100 kΩ pull-up (optional).
- EN: slide switch common, 1 MΩ to GND.

### 4.4 Fuel gauge – MAX17048G+T10 (TDFN-8 2×2)
Pins: 1 CTG, 2 CELL, 3 VDD, 4 GND, 5 ALRT, 6 QSTRT, 7 SCL, 8 SDA, EP.
- VDD → BAT+ (after protection), 0.1 µF to GND. CELL → BAT+ (not internally connected on '48). CTG, QSTRT, EP → GND.
- ALRT → nRF GPIO, 10 kΩ pull-up to 3V3. I²C 0x36.
- When 3V3 is off, SDA/SCL fall low → it auto-sleeps after ≤2.5 s (by design).

### 4.5 Barometer – Bosch BMP581 (LGA-10 2×2)
Pins: 1 VDDIO, 2 SCK/SCL, 3 VSS, 4 SDI/SDA, 5 SDO, 6 CSB, 7 INT, 8 VSS, 9 VSS, 10 VDD.
- VDD, VDDIO → 3V3, 100 nF each. Optional 0 Ω/10 Ω in VDD (Bosch inrush note applies to <10 µs ramps; TPS63802 soft-start is ~224 µs, so fit 0 Ω).
- CSB → VDDIO (I²C mode). SDO → GND → address **0x46**. INT → nRF GPIO.
- Same 3V3 rail as the pull-ups (Bosch: no interface pin may be held high while VDDIO is off).
- Place at the board edge next to the VT-BPQ01BK-NO8001 vent, short open air path. Don't aim hot air into the port; no flux scrubbing.

### 4.6 Light sensor – Vishay VEML7700 (4-pin, 6.8 × 2.35)
Pins: 1 SCL, 2 VDD, 3 GND, 4 SDA. VDD 3V3 + 100 nF. I²C 0x10. Under a clear window, shielded from the front-light glow.

### 4.7 Bell – Diodes PAM8904EGPR (U-QFN2020-12) + TDK PS1240P02BT
Pins (12-pin): 1 EN1, 2 EN2, 3 DIN, 4 CN1, 5 GND, 6 VO2, 7 VO1, 8 CN2, 9 CP1, 10 VOUT, 11 CP2, 12 VIN (+EP → GND, **VERIFY** EP).
- VIN = 3V3 (3× mode allowed up to 4.5 V; VOUT ≈ 3×3.3 = ~9.9 V < 13.5 V max). Running from VBAT (4.2 V) would put 3× mode at 12.6 V, too close to the limit.
- CIN 2.2 µF, COUT 2.2 µF/25 V, C1 (CP1–CN1) 1 µF/25 V, C2 (CP2–CN2) 1 µF/25 V.
- EN1, EN2 → nRF GPIOs (volume: 1×/2×/3×, or shutdown). DIN → nRF PWM (≈4 kHz, PS1240 resonance).
- Piezo across VO1/VO2 (differential, ≈20 Vpp). **VERIFY** PS1240P02BT max drive voltage.

### 4.8 MCU – Raytac MDBT50Q-1MV2 (nRF52840, chip antenna)
- Module includes 32 MHz crystal and the REG1 DC/DC inductor. It does **not** include the 32.768 kHz crystal (Raytac §8 notes). ANT requires a ±50 ppm LF crystal → **fit X2**: Epson FC-135 32.7680KA-A3 (±20 ppm) + 2 load caps, C = 2 × (CL − ~3 pF) → for CL 12.5 pF ≈ 18 pF (**VERIFY** CL of the chosen crystal).
- Power: Raytac reference **8.3** (3V3 < 3.6 V → VDD and VDDH tied to 3V3, REG0 off) combined with **8.4** for USB (VBUS pin ← USB VBUS, 4.7 µF). Decoupling exactly as the Raytac reference schematic.
- NFC unused (P0.09/P0.10 usable as GPIO, set in UICR). P0.00/P0.01 = crystal. P0.18 = nRESET.
- USB D+/D− → USB-C via USBLC6-2SC6. CC1/CC2: 5.1 kΩ each to GND.
- SWD: 2×5 1.27 mm header (SWDIO, SWDCLK, nRESET, 3V3, GND). Load Adafruit nRF52 bootloader once, then USB/UF2 updates.

### 4.9 Display – GDEY037T03-FT21 (24-pin + 6-pin touch + 6-pin front light)
24-pin FPC pinout as used on Good Display's DESPI-C02 (**VERIFY** against the GDEY037T03 spec, UC8253):
1 NC, 2 GDR, 3 RESE, 4 VGL, 5 VGH, 6 TSCL (NC), 7 TSDA (NC), 8 BS, 9 BUSY, 10 RES#, 11 D/C, 12 CS#, 13 SCLK, 14 SDI, 15 VDDIO, 16 VCI, 17 VSS, 18 VDD, 19 VPP, 20 VSH, 21 PREVGH, 22 VSL, 23 PREVGL, 24 VCOM.

Booster (copied from the DESPI-C02 v1.0 schematic):
- L1 10 µH ≥1 A from 3V3 to switch node; Q1 Si1308EDL N-FET, gate = GDR (10 kΩ GDR→GND), drain = switch node, source = RESE.
- RESE → **0.47 Ω** to GND (UC-series controller; 3 Ω is for SSD).
- D3 MBR0530: switch node → PREVGH (anode at switch node).
- C3 4.7 µF/25 V from switch node to node N; D2 MBR0530: N → GND (anode at N); D1 MBR0530: PREVGL → N (anode at PREVGL).
- Caps to GND: VGL 4.7 µF, VGH 4.7 µF, PREVGH 4.7 µF, PREVGL 4.7 µF, VSH 4.7 µF, VSL 4.7 µF (all ≥25 V; prefer 35–50 V for PREVGH/PREVGL/VGH/VGL because of DC-bias derating), VDD 1 µF/50 V, VPP 1 µF/50 V, VCOM 1 µF/50 V, 3V3 at VCI/VDDIO 4.7 µF + 1 µF.
- BS → GND (4-wire SPI).
- 6-pin touch (FT6336U on panel) and 6-pin front light: pinouts **VERIFY** from the GDEY037T03-FT21 drawing (expected touch: VDD, GND, RST, INT, SDA, SCL; front light: LED+/LED−).
- Front light: LED+ → 3V3, LED− → Si1308EDL drain (low-side), gate via 100 Ω from nRF PWM, 100 kΩ gate pull-down. 0 Ω series footprint for current trim. ≤60 mA.
- FPC connectors: Hirose FH12 series. **VERIFY** contact side (top/bottom) matches the panel FPC's exposed contacts and fold direction.

### 4.10 Breakouts (bottom side, castellated)
- XIAO ESP32-C3: 3V3 (from TPS22918 #2), GND, UART TX/RX to nRF. Flash it through its own USB-C before assembly.
- Seeed L76K: 3V3 (TPS22918 #1), GND, UART TX/RX, optional PPS.
- TPS22918DBVR (SOT-23-6, leaded): VIN 3V3 + 1 µF, VOUT + 0.1 µF (+ load bulk), ON from nRF, CT/QOD per datasheet (**VERIFY**).

### 4.11 I²C bus
SDA/SCL: 4.7 kΩ pull-ups to 3V3. Devices: VEML7700 0x10, MAX17048 0x36, FT6336U touch 0x38, BMP581 0x46. No conflicts.

## 5. nRF52840 pin allocation (proposal)
Avoid P1.10–P1.15 (standard drive, low frequency only) for SPI/UART/PWM. **VERIFY** each pin is brought out on the MDBT50Q pin table.

| Function | Pin |
|---|---|
| EPD SCK / MOSI / CS / DC / RST / BUSY | P0.14 / P0.15 / P0.16 / P0.17 / P0.19 / P0.20 |
| I²C SDA / SCL | P0.24 / P0.25 |
| Touch INT / RST | P0.22 / P0.23 |
| BMP581 INT | P0.21 |
| MAX17048 ALRT | P0.12 |
| GPS UART TX / RX, GPS enable | P0.06 / P0.08, P0.07 |
| ESP32 UART TX / RX, ESP enable | P0.26 / P0.27, P0.04 |
| Piezo DIN (PWM), EN1, EN2 | P0.11, P1.01, P1.02 |
| Front-light PWM | P0.29 |
| Buttons 1–3 | P1.10, P1.11, P1.12 |
| Charger CHG / PGOOD, 3V3 PG | P1.13, P1.14, P1.15 |
| USB D+ / D− | dedicated pins |
| SWDIO / SWDCLK / nRESET | dedicated / P0.18 |
| LF crystal | P0.00 / P0.01 |
| Spare | P0.02, P0.03, P0.05, P0.28, P0.30, P0.31, P1.00, P1.03–P1.09 |

## 6. Open items before schematic capture
1. GDEY037T03-FT21 spec + drawing (Good Display site returned 403 to me): confirm 24-pin pinout for UC8253, RESE value, touch/front-light pinouts, FPC exit positions and contact side.
2. Raytac MDBT50Q reference schematics 8.3/8.4 (decoupling values) and footprint package from Raytac's support page.
3. GPS antenna placement and the L76K antenna type.
4. Cell placement: behind the stem (current) or beside it (thinner).
5. Button count/positions and whether they sit under a printed or silicone membrane (PTS526 SM15 is only IP40).
