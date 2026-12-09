# CLAUDE.md — bikecomputer

Guidance for coding agents (Hermes / Claude Code) picking up this repo.

## What this is
DIY GPS bike computer mainboard designed by Chris Mak. Hardware only so far (no firmware yet).
The PCB is **generated from Python**, autorouted with Freerouting, and fixed up with small scripts.
Companion PC app: BroomWagon (formerly ErgRide), repo `TheCmak/trainer-app` — rides sync to it / Strava.

## Hard rules
- **Never commit or push unless Chris explicitly says to.** Leave changes uncommitted for review.
- Commit identity for this repo is the GitHub no-reply address (already set in local git config) — never the work email.
- **Board outline: 53 x 115 mm rectangle. Never wider than 53 mm** (display width). Display (GDEY037T03-FT21, 93 x 53) covers y 0–95 on the top side; y 95–115 is the visible strip (buttons, USB-C, light sensor).
- **All bottom-terminated parts (QFN, DFN, LGA, modules, BGA-like) go on the TOP side** (display side) so the board can be hot-air/hand assembled single-sided. Bottom side = 18650 cell (x ~17–36, y ~8–74, keep clear), BMP581 baro (under vent), JSTs, USB-C, test pads, 2-terminal parts only.
- GPS performance is top priority: MAX-M10S + 18 mm patch stay at the top of the board, nothing over the patch. Wi-Fi (ESP32-C3) may compromise.
- Prefer discrete parts over breakout boards; avoid Adafruit. Source from Digi-Key.ca, prices in **CAD**.
- Connector pin convention: pin 1 = left pin viewed from the mating face.

## Source of truth
`kicad/tools/board_gen.py` defines every component, footprint, position (mm, board-local, origin top-left; script offsets OX=100, OY=50), side, rotation and pad→net mapping, plus net classes and design rules. **Edit board_gen.py, not the .kicad_pcb** — regenerating overwrites the board and discards routing.

Key net classes: Default 0.15 mm; `Power` 0.35 mm; `HiCur` 0.6 mm (3 A charge path: VBUS, PMID, CHG_SW, VSYS, BAT, CELL_N, FS_D). Inner layers: In1 = GND plane, In2 = 3V3 plane (+GND region).

## Toolchain (Windows PC)
- KiCad **10.0.8** (9.0.8 still installed side-by-side as fallback; boards saved by 10 can't be opened in 9). Python: `"$LOCALAPPDATA/Programs/KiCad/10.0/bin/python.exe"` (has `pcbnew`); CLI: `.../bin/kicad-cli.exe`. `board_gen.py` takes footprints from whichever KiCad runs it.
- Plain scripts (no pcbnew): `py -3.12`.
- Freerouting CLI 2.6.0: `"$LOCALAPPDATA/freerouting/cli/freerouting-cli.exe"`.
- Shell is git-bash; run from `kicad/`.

## Pipeline (run from kicad/)
```bash
K="$LOCALAPPDATA/Programs/KiCad/10.0/bin"; KC="$K/kicad-cli.exe"
"$K/python.exe" tools/board_gen.py                                   # place + netlist
"$KC" pcb drc --format json --severity-all -o drc0.json bikecomp.kicad_pcb
py -3.12 tools/drcsum.py drc0.json shorting_items,clearance,courtyards_overlap,hole_clearance,solder_mask_bridge,copper_edge_clearance
#   ^ must be clean (only unconnected/silk/lib warnings) before routing
cp bikecomp.kicad_pcb bikecomp_unrouted.kicad_pcb
"$K/python.exe" tools/specctra.py bikecomp.kicad_pcb export bikecomp.dsn
py -3.12 tools/dsn_prep.py bikecomp.dsn bikecomp_fr.dsn             # inner layers -> power planes
timeout 3600 "$LOCALAPPDATA/freerouting/cli/freerouting-cli.exe" -de bikecomp_fr.dsn -do bikecomp.ses -mp 40 -mt 8   # ~10-30 min, run in background; -mt 8 parallelises the optimizer
"$K/python.exe" tools/specctra.py bikecomp.kicad_pcb import bikecomp.ses   # imports tracks + refills zones
"$K/python.exe" tools/minwidth.py bikecomp.kicad_pcb                 # allow 0.09 mm neck-downs (JLC multilayer min)
"$KC" pcb drc --format json --severity-all -o drc_final.json bikecomp.kicad_pcb
"$K/python.exe" tools/postfix.py bikecomp.kicad_pcb drc_final.json  # starved thermals -> full connect, edge vias
"$K/python.exe" tools/via_ring.py bikecomp.kicad_pcb                # fix vias with too-small annular ring
# then re-run DRC (and postfix again if new starved_thermal appear); target: 0 unconnected, 0 electrical errors
# (silk/lib_footprint warnings are cosmetic). Edge-hugging tracks: tools/edge_fix.py NET LAYER X_OLD X_NEW WIDTH
```
Exports: gerbers (F/In1/In2/B Cu, paste, silk, mask, Edge.Cuts) + drill + pos into `kicad/fab/`, zipped to `kicad/bikecomp-fab.zip`; renders via `kicad-cli pcb render` into `kicad/renders/`; BOM via `py -3.12 tools/make_bom.py` (writes `bom-mainboard.csv`; prices table `M` inside the script, many are estimates).

Helper scripts: `edge_fix.py` (move/narrow an edge-hugging track run), `via_ring.py` (annular-ring fix), `bbox.py` (footprint extents), `nudge.py` / `shift_x.py` / `neck_sda.py` (targeted post-route track fixes), `fpinfo.py` / `padnames.py` (inspect library footprints), `drcsum.py` (summarise DRC JSON).

Pitfalls:
- Through-hole buzzer BZ1 (bottom) pads at (6,57) and (11,57) poke through to the top — keep top parts clear.
- Mounting holes H1/H2 (x 0–5 / 48–53, y 37.5–42.5) and H3 (x 0–5, y 61.5–66.5).
- Freerouting sometimes hugs the board edge (copper_edge_clearance) — fix with edge_fix/postfix/nudge rather than re-routing.
- KiCad 10 pcbnew: `PCB_VIA.GetWidth()` needs a layer arg (`GetWidth(pcbnew.F_Cu)`); calling it bare pops a blocking assert dialog and the script hangs. Zone keepout `SetDoNotAllowCopperPour` → `SetDoNotAllowZoneFills`. USB-C library shield pads renamed `S1` → `SH` (aliased in board_gen).
- Freerouting's optimizer can take >20 min single-threaded; a too-short `timeout` kills it before the .ses is written (import then returns False and the board looks unrouted).
- SW1 (Alps SKRTLAE010) library pads are trimmed in board_gen (`trim_skrt`) to keep 0.25 mm from the peg NPTHs.
- Save a `bikecomp_revN_routed.kicad_pcb` copy before regenerating (only the latest one is tracked in git; older copies are .gitignored).

## Current design (rev 4)
- nRF52840 (MDBT50Q-1MV2) ANT+/BLE + USB; FC-135 32.768 kHz crystal (ANT needs ≤50 ppm).
- ESP32-C3-WROOM-02 for Wi-Fi sync, load-switched (TPS22918), off while riding.
- MAX-M10S GPS + Taoglas GP.1575.18.4.A.02 patch.
- GDEY037T03-FT21 3.7" e-ink (UC8253, 24-pin FPC J2) + FT6336U touch (6-pin J3) + 9-LED front light (6-pin J4, 10 Ω, MOSFET PWM).
- W25N02KV 256 MB SPI NAND (rides, maps, routes).
- BMP581 baro (bottom), VEML7700 light (next to SW4), PAM8904 piezo driver (3V3, 3x mode) + PS1240 piezo.
- Power: BQ25895 switching charger (ICHG 3 A = 1C for Molicel P30B via I2C; 2.048 A default when MCU off; ILIM 120 Ω ≈ 3 A; TS divider 5.23k/30.1k + 10k NTC TH1 on bottom by cell; D+/D- shared with nRF USB) → VSYS → TPS63802 buck-boost 3V3.
- Solar: BQ25504 boost/MPPT (ROC 4.02M/15.8M ≈ 80 % Voc; VBAT_OV ≈ 4.09 V; UV ≈ 3.0 V — **verify with TI SLURAQ1/SLUC484**) for Xunzel MS2V5025 via JST-PH J6 (bottom).
- Battery: one 18650 on solder tabs TP1/TP2, **or** pouch LiPo on JST-PH J7 (bottom, pin1 +, 2 A max) — fit only one. DW01A + FS8205A protection, MAX17048 fuel gauge.
- Power button SW1 (Alps SKRTLAE010 side push, right edge beside Q3): soft latch — button → BAT54C → TPS63802 EN; nRF PWR_HOLD keeps it on; Q4 level-shifts button to nRF. Firmware must enable the watchdog.
- Buttons SW2–SW4 PTS810 in the bottom strip. USB-C: Amphenol 124019772112A IP68 (bottom, edge-centred), 5.1k CC pull-downs (no PD).

## Open items before ordering
- Rev 4 is routed **on KiCad 10**: 0 unconnected, 0 electrical DRC errors (165 cosmetic silk/lib warnings). `kicad/fab/` + `bikecomp-fab.zip` match. Backup copy: `kicad/bikecomp_rev4_routed.kicad_pcb`.
- 3 A path routed at 0.6 mm with short 0.25–0.4 mm neck-downs at the QFN/TSSOP pins; consider widening/pouring BAT/VBUS on outer layers for a cooler 1C charge.
- Display FPC pinouts + contact side (Good Display spec PDFs return 403 — get from seller).
- Patch-antenna feed position; GPS RF trace width for JLC 4-layer stack-up.
- VEML7700 custom footprint pin-1 orientation.
- BMP581: Bosch says no traces/vias under it — autorouter wasn't constrained.
- MAX-M10S stock at Digi-Key; verify estimated prices.
- Optional: GPS V_BCKP backup LDO for warm starts (discussed, not added).
- Thermal: ~1 W in BQ25895 + ~0.4 W in FS8205A at 3 A inside sealed housing.

## Firmware plan (not started)
Zephyr / nRF Connect SDK + Garmin ANT add-on (sdk-ant) on nRF52840; FIT SDK for .fit logging; littlefs + Dhara on NAND; GxEPD2-derived UC8253 driver; ESP-IDF sync app on ESP32-C3 (mDNS → BroomWagon, fallback Strava); BroomWagon gets a device-sync API, map tile builder (Geofabrik Ontario OSM → compact tiles) and course builder.
