# Bike computer main board generator (KiCad 10 pcbnew; also runs on 9).
# The component/net tables below ARE the schematic for rev 0.
# Run with KiCad's python:  "%LOCALAPPDATA%\Programs\KiCad\10.0\bin\python.exe" board_gen.py
import os, sys, json
import pcbnew
from pcbnew import VECTOR2I, FromMM as MM

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bikecomp.kicad_pcb")
FP = os.path.join(os.path.dirname(os.path.dirname(sys.executable)), "share", "kicad", "footprints")  # footprints of the KiCad that runs this script
OX, OY = 100.0, 50.0          # board origin offset (mm)
W, H = 53.0, 115.0            # board size
DISP_H = 95.0                 # display covers y 0..95 on the top side

board = pcbnew.BOARD()
board.SetCopperLayerCount(4)
ds = board.GetDesignSettings()
ds.SetCopperLayerCount(4)

# ---------------------------------------------------------------- nets
nets = {}
def net(name):
    if name is None:
        return None
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n
    return nets[name]

# ---------------------------------------------------------------- custom footprints
def add_rect_pad(fp, num, x, y, w, h, layers="smd"):
    p = pcbnew.PAD(fp)
    p.SetNumber(num)
    p.SetShape(pcbnew.PAD_SHAPE_RECT)
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Paste); ls.AddLayer(pcbnew.F_Mask)
    p.SetLayerSet(ls)
    p.SetSize(VECTOR2I(MM(w), MM(h)))
    p.SetPosition(VECTOR2I(MM(x), MM(y)))
    fp.Add(p)

def add_rect_gfx(fp, layer, x0, y0, x1, y1, width=0.05):
    for (a, b) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        s = pcbnew.PCB_SHAPE(fp)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(layer)
        s.SetStart(VECTOR2I(MM(a[0]), MM(a[1]))); s.SetEnd(VECTOR2I(MM(b[0]), MM(b[1])))
        s.SetWidth(MM(width))
        fp.Add(s)

def new_custom(name):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID("bikecomp", name))
    return fp

def fp_bmp581():
    # Bosch BMP581 LGA-10 2.0x2.0, top view (DS fig. 23 / 32). Pads 0.33 sq.
    fp = new_custom("Bosch_BMP581_LGA-10_2x2mm")
    pads = {"2": (-0.25, -0.7625), "1": (0.25, -0.7625),
            "3": (-0.7625, -0.5), "4": (-0.7625, 0.0), "5": (-0.7625, 0.5),
            "10": (0.7625, -0.5), "9": (0.7625, 0.0), "8": (0.7625, 0.5),
            "6": (-0.25, 0.7625), "7": (0.25, 0.7625)}
    for n, (x, y) in pads.items():
        add_rect_pad(fp, n, x, y, 0.33, 0.33)
    add_rect_gfx(fp, pcbnew.F_Fab, -1.0, -1.0, 1.0, 1.0, 0.1)
    add_rect_gfx(fp, pcbnew.F_CrtYd, -1.3, -1.3, 1.3, 1.3)
    return fp

def fp_pam8904():
    # Diodes W-QFN2020-12 (Type US): pitch 0.4, pads 0.5x0.25, tips span 2.3, EP 1.0x1.0
    fp = new_custom("Diodes_W-QFN2020-12_TypeUS")
    c = 0.9
    for i, y in enumerate([-0.4, 0.0, 0.4]):            # 1..3 left, top->bottom
        add_rect_pad(fp, str(1 + i), -c, y, 0.5, 0.25)
    for i, x in enumerate([-0.4, 0.0, 0.4]):            # 4..6 bottom, left->right
        add_rect_pad(fp, str(4 + i), x, c, 0.25, 0.5)
    for i, y in enumerate([0.4, 0.0, -0.4]):            # 7..9 right, bottom->top
        add_rect_pad(fp, str(7 + i), c, y, 0.5, 0.25)
    for i, x in enumerate([0.4, 0.0, -0.4]):            # 10..12 top, right->left
        add_rect_pad(fp, str(10 + i), x, -c, 0.25, 0.5)
    add_rect_pad(fp, "13", 0, 0, 1.0, 1.0)
    add_rect_gfx(fp, pcbnew.F_Fab, -1.0, -1.0, 1.0, 1.0, 0.1)
    add_rect_gfx(fp, pcbnew.F_CrtYd, -1.45, -1.45, 1.45, 1.45)
    return fp

def fp_veml7700():
    # Vishay VEML7700: 4 pads 0.7x1.6, pitch 1.27 (DS p.10). Pin 1 at -x (VERIFY).
    fp = new_custom("Vishay_VEML7700")
    for i, x in enumerate([-1.905, -0.635, 0.635, 1.905]):
        add_rect_pad(fp, str(i + 1), x, 0, 0.7, 1.6)
    add_rect_gfx(fp, pcbnew.F_Fab, -3.4, -1.175, 3.4, 1.175, 0.1)
    add_rect_gfx(fp, pcbnew.F_CrtYd, -3.65, -1.4, 3.65, 1.4)
    return fp

def fp_tps63802():
    # TI DLA0010A VSON-HR land pattern (DS p.36)
    fp = new_custom("TI_DLA0010A_VSON-HR-10")
    for i, y in enumerate([-1.0, -0.5, 0.0, 0.5, 1.0]):
        add_rect_pad(fp, str(1 + i), -0.9, y, 0.6, 0.25)
    for num, y in [("10", -1.0), ("9", -0.5), ("7", 0.5), ("6", 1.0)]:
        add_rect_pad(fp, num, 0.75, y, 0.9, 0.25)
    add_rect_pad(fp, "8", 0.55, 0.0, 1.3, 0.25)
    add_rect_gfx(fp, pcbnew.F_Fab, -1.0, -1.5, 1.0, 1.5, 0.1)
    add_rect_gfx(fp, pcbnew.F_CrtYd, -1.45, -1.75, 1.45, 1.75)
    return fp

def fp_patch():
    # Taoglas GP.1575.18.4.A.02: 18x18x4 ceramic patch, feed pin 1 mm off centre.
    # Top: ground plane with a 3 mm clear ring. Bottom: 2.5 mm solder pad. 0.95 mm hole.
    fp = new_custom("Taoglas_GP1575_18x18_Patch")
    fx = -1.0
    p = pcbnew.PAD(fp); p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(VECTOR2I(MM(2.2), MM(2.2)))
    p.SetDrillSize(VECTOR2I(MM(1.1), MM(1.1))); p.SetLayerSet(pcbnew.PAD.PTHMask())
    p.SetPosition(VECTOR2I(MM(fx), 0)); fp.Add(p)
    import math
    z = pcbnew.ZONE(fp); z.SetIsRuleArea(True); z.SetLayer(pcbnew.F_Cu)
    (getattr(z, 'SetDoNotAllowZoneFills', None) or z.SetDoNotAllowCopperPour)(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ol = z.Outline(); ol.NewOutline()
    for k in range(16):
        a = 2 * math.pi * k / 16
        ol.Append(MM(fx + 1.6 * math.cos(a)), MM(1.6 * math.sin(a)))
    fp.Add(z)
    add_rect_gfx(fp, pcbnew.F_Fab, -9, -9, 9, 9, 0.1)
    add_rect_gfx(fp, pcbnew.F_CrtYd, -9.25, -9.25, 9.25, 9.25)
    return fp

CUSTOM = {"PATCH": fp_patch, "BMP581": fp_bmp581, "PAM8904": fp_pam8904, "VEML7700": fp_veml7700, "TPS63802": fp_tps63802}

LIB = {
 "MDBT50Q": ("RF_Module", "Raytac_MDBT50Q"),
 "VQFN16": ("Package_DFN_QFN", "VQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm"),
 "TDFN8": ("Package_DFN_QFN", "TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm"),
 "USBC": ("Connector_USB", "USB_C_Receptacle_Amphenol_124019772112A"),
 "FH12_24": ("Connector_FFC-FPC", "Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal"),
 "FH12_6": ("Connector_FFC-FPC", "Hirose_FH12-6S-0.5SH_1x06-1MP_P0.50mm_Horizontal"),
 "SIDEBTN": ("Button_Switch_SMD", "SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010"),
 "SOT23": ("Package_TO_SOT_SMD", "SOT-23"),
 "TACT": ("Button_Switch_SMD", "SW_SPST_PTS810"),
 "PIEZO": ("Buzzer_Beeper", "Buzzer_TDK_PS1240P02BT_D12.2mm_H6.5mm"),
 "XTAL": ("Crystal", "Crystal_SMD_3215-2Pin_3.2x1.5mm"),
 "SWD": ("Connector_PinHeader_1.27mm", "PinHeader_2x05_P1.27mm_Vertical_SMD"),
 "SOT236": ("Package_TO_SOT_SMD", "SOT-23-6"),
 "SC70": ("Package_TO_SOT_SMD", "SOT-323_SC-70"),
 "SOD123": ("Diode_SMD", "D_SOD-123"),
 "TSSOP8": ("Package_SO", "TSSOP-8_4.4x3mm_P0.65mm"),
 "L2016": ("Inductor_SMD", "L_Murata_DFE201610P"),
 "L3030": ("Inductor_SMD", "L_Taiyo-Yuden_NR-30xx"),
 "C0603": ("Capacitor_SMD", "C_0603_1608Metric"),
 "C0805": ("Capacitor_SMD", "C_0805_2012Metric"),
 "R0603": ("Resistor_SMD", "R_0603_1608Metric"),
 "R0805": ("Resistor_SMD", "R_0805_2012Metric"),
 "TPAD": ("TestPoint", "TestPoint_THTPad_2.0x2.0mm_Drill1.0mm"),
 "HOLE": ("MountingHole", "MountingHole_2.2mm_M2"),
 "TPAD3": ("TestPoint", "TestPoint_Pad_3.0x3.0mm"),
 "TPAD15": ("TestPoint", "TestPoint_Pad_1.5x1.5mm"),
 "MAXM10": ("RF_GPS", "ublox_MAX"),
 "ESP32C3": ("RF_Module", "ESP32-C3-WROOM-02"),
"QFN24TI": ("Package_DFN_QFN", "Texas_RTW_WQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm_ThermalVias"),
 "QFN16": ("Package_DFN_QFN", "VQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm_ThermalVias"),
 "L4020": ("Inductor_SMD", "L_Coilcraft_XAL4020-XXX"),
 "L4018": ("Inductor_SMD", "L_Coilcraft_LPS4018"),
 "JSTPH2": ("Connector_JST", "JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal"),
 "WSON8": ("Package_SON", "WSON-8-1EP_8x6mm_P1.27mm_EP3.4x4.3mm"),
}

# ---------------------------------------------------------------- component table
# ref, value, footprint key, x, y, rot, side ('F'/'B'), {pad: net}
C = []
def add(ref, val, fpk, x, y, rot, side, pads):
    C.append(dict(ref=ref, val=val, fp=fpk, x=x, y=y, rot=rot, side=side, pads=pads))

def two(a, b):
    return {"1": a, "2": b}

# --- MCU (exposed strip, bottom-left corner, antenna at board bottom edge)
nrf = {"1": "GND", "2": "GND", "15": "GND", "33": "GND", "55": "GND",
       "28": "+3V3", "30": "+3V3", "32": "VBUS", "34": "USB_DM", "35": "USB_DP",
       "17": "XL1", "18": "XL2", "40": "NRESET", "51": "SWDIO", "53": "SWDCLK",
       "36": "EPD_SCK", "39": "EPD_MOSI", "38": "EPD_CS", "41": "EPD_DC", "42": "EPD_RST", "44": "EPD_BUSY",
       "48": "I2C_SDA", "49": "I2C_SCL", "46": "TP_INT", "45": "TP_RST", "43": "BARO_INT", "29": "FG_ALRT",
       "22": "GPS_RXD", "24": "GPS_TXD", "23": "GPS_EN",
       "19": "ESP_RXD", "16": "ESP_TXD", "20": "ESP_EN",
       "27": "PZ_DIN", "61": "PZ_EN1", "50": "PZ_EN2", "10": "FL_PWM",
       "3": "BTN1", "4": "BTN2", "5": "BTN3", "6": "CHG_ST", "7": "CHG_INT", "8": "PG3V3",
       "13": "FLASH_CS", "14": "FLASH_MISO", "12": "ESP_IO9",
       "9": "PWR_HOLD", "11": "PWR_BTN_SENSE"}
add("U1", "MDBT50Q-1MV2", "MDBT50Q", 6.4, 106.6, 180, "F", nrf)
add("Y1", "32.768kHz FC-135", "XTAL", 15.5, 97.6, 0, "F", two("XL1", "XL2"))
add("C35", "18pF", "C0603", 13.9, 100.6, 90, "F", two("XL1", "GND"))
add("C36", "18pF", "C0603", 17.1, 100.6, 90, "F", two("XL2", "GND"))
add("C33", "10uF", "C0603", 14.2, 103.4, 0, "F", two("+3V3", "GND"))
add("C34", "100nF", "C0603", 14.2, 105.2, 0, "F", two("+3V3", "GND"))
add("C2", "4.7uF", "C0603", 14.2, 107.0, 0, "F", two("VBUS", "GND"))

# --- Display connector + booster (24-pin FPC lands just below the display edge)
j2 = {"1": None, "2": "GDR", "3": "RESE", "4": "EPD_VGL", "5": "EPD_VGH", "6": None, "7": None,
      "8": "GND", "9": "EPD_BUSY", "10": "EPD_RST", "11": "EPD_DC", "12": "EPD_CS", "13": "EPD_SCK",
      "14": "EPD_MOSI", "15": "+3V3", "16": "+3V3", "17": "GND", "18": "EPD_VDD", "19": "EPD_VPP",
      "20": "EPD_VSH", "21": "PREVGH", "22": "EPD_VSL", "23": "PREVGL", "24": "EPD_VCOM", "MP": None}
add("J2", "FH12-24S-0.5SH(55)", "FH12_24", 28.0, 99.0, 180, "F", j2)
add("L2", "10uH NR3015", "L3030", 18.0, 85.0, 0, "F", two("+3V3", "EPD_SW"))
add("Q1", "Si1308EDL", "SC70", 22.5, 85.0, 0, "F", {"1": "GDR", "2": "RESE", "3": "EPD_SW"})
add("R23", "10k", "R0603", 22.5, 88.0, 0, "F", two("GDR", "GND"))
add("R24", "0.47R 1%", "R0603", 22.5, 82.0, 0, "F", two("RESE", "GND"))
add("D3", "MBR0530", "SOD123", 27.0, 82.0, 0, "F", {"1": "PREVGH", "2": "EPD_SW"})
add("D2", "MBR0530", "SOD123", 27.0, 85.0, 0, "F", {"1": "GND", "2": "EPD_N"})
add("D1", "MBR0530", "SOD123", 27.0, 88.0, 0, "F", {"1": "EPD_N", "2": "PREVGL"})
add("C21", "4.7uF 25V", "C0805", 31.5, 85.0, 90, "F", two("EPD_SW", "EPD_N"))
ecap = [("C22", "4.7uF 25V", "C0805", "EPD_VGL"), ("C23", "4.7uF 25V", "C0805", "EPD_VGH"),
        ("C24", "4.7uF 25V", "C0805", "PREVGH"), ("C25", "4.7uF 25V", "C0805", "PREVGL"),
        ("C26", "4.7uF 25V", "C0805", "EPD_VSH"), ("C27", "4.7uF 25V", "C0805", "EPD_VSL"),
        ("C28", "1uF 50V", "C0805", "EPD_VDD"), ("C29", "1uF 50V", "C0805", "EPD_VPP"),
        ("C30", "1uF 50V", "C0805", "EPD_VCOM"), ("C31", "4.7uF", "C0805", "+3V3"),
        ("C32", "1uF", "C0603", "+3V3")]
for i, (r, v, f, n) in enumerate(ecap):
    add(r, v, f, 17.0 + (i % 6) * 3.4, 91.8 if i < 6 else 78.5, 90, "F", two(n, "GND"))

# --- Front light connector + driver
add("J4", "FH12-6S-0.5SH(55) front light", "FH12_6", 47.0, 99.0, 180, "F",
    {"1": "FL_A", "2": "FL_A", "3": "FL_A", "4": "FL_K", "5": "FL_K", "6": "FL_K", "MP": None})
add("Q2", "Si1308EDL", "SC70", 45.0, 92.0, 0, "F", {"1": "FL_G", "2": "GND", "3": "FL_K"})
add("R20", "100R", "R0603", 41.5, 92.0, 0, "F", two("FL_PWM", "FL_G"))
add("R21", "100k", "R0603", 41.5, 90.2, 0, "F", two("FL_G", "GND"))
add("R22", "10R 0805", "R0805", 48.0, 88.8, 0, "F", two("+3V3", "FL_A"))

# --- Touch connector (long tail folds back under the display)
add("J3", "FH12-6S-0.5SH(55) touch", "FH12_6", 8.0, 88.0, 0, "F",
    {"1": "+3V3", "2": "GND", "3": "TP_RST", "4": "TP_INT", "5": "I2C_SDA", "6": "I2C_SCL", "MP": None})

# --- Buttons + light sensor (exposed strip)
for i, x in enumerate([17.8, 38.5, 48.3]):
    add(f"SW{2+i}", "PTS810", "TACT", x, 110.8, 0, "F", two(f"BTN{1+i}", "GND"))
add("U6", "VEML7700", "VEML7700", 45.3, 105.5, 0, "F", {"1": "I2C_SCL", "2": "+3V3", "3": "GND", "4": "I2C_SDA"})
add("C12", "100nF", "C0603", 40.4, 105.5, 90, "F", two("+3V3", "GND"))

# --- USB (bottom side, bottom edge)
usb = {"A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS", "A1": "GND", "A12": "GND", "B1": "GND",
       "B12": "GND", "S1": "GND", "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP",
       "A7": "USB_DM", "B7": "USB_DM", "A8": None, "B8": None}
add("J1", "124019772112A IP68", "USBC", 30.0, 110.62, 0, "B", usb)
add("U10", "USBLC6-2SC6", "SOT236", 30.0, 103.0, 0, "B",
    {"1": "USB_DP", "6": "USB_DP", "3": "USB_DM", "4": "USB_DM", "2": "GND", "5": "VBUS"})
add("R1", "5.1k", "R0603", 36.5, 104.0, 90, "B", two("CC1", "GND"))
add("R2", "5.1k", "R0603", 38.5, 104.0, 90, "B", two("CC2", "GND"))

# --- SWD (bottom side)
add("J5", "SWD 2x5 1.27", "SWD", 20.0, 102.0, 0, "B",
    {"1": "+3V3", "2": "SWDIO", "3": "GND", "4": "SWDCLK", "5": "GND", "6": None, "7": None, "8": None,
     "9": "GND", "10": "NRESET"})

# --- Long-press power button (side-actuated, right edge). Soft latch:
#     button -> D4a -> EN3V3 ; nRF PWR_HOLD -> D4b -> EN3V3 ; R13 1M pulls EN low.
#     Q4 level-shifts the (VSYS-level) button node to an nRF input.
add("SW1", "SKRTLAE010 power", "SIDEBTN", 51.0, 51.5, 90, "F",
    {"1": "VSYS", "2": "PWR_BTN", "MP": None, "": None})
add("D4", "BAT54C", "SOT23", 35.5, 77.5, 0, "F", {"1": "PWR_BTN", "2": "PWR_HOLD", "3": "EN3V3"})
add("R32", "100k", "R0603", 33.4, 74.0, 90, "F", two("PWR_BTN", "GND"))
add("Q4", "Si1308EDL", "SC70", 36.4, 74.0, 0, "F", {"1": "PWR_BTN", "2": "GND", "3": "PWR_BTN_SENSE"})
add("R33", "100k", "R0603", 36.4, 71.0, 0, "F", two("PWR_BTN_SENSE", "+3V3"))
add("R34", "100k", "R0603", 33.4, 80.5, 90, "F", two("PWR_HOLD", "GND"))

# --- Charger: BQ25895 switching charger, 1C (3 A) for Molicel P30B. I2C-programmed (ICHG/IINLIM/VREG),
#     defaults to 2.048 A standalone when the nRF is off. Top side, centre, under display.
add("U2", "BQ25895RTWR", "QFN24TI", 30.0, 52.0, 0, "F",
    {"1": "VBUS", "2": "USB_DP", "3": "USB_DM", "4": "CHG_ST", "5": "I2C_SCL", "6": "I2C_SDA", "7": "CHG_INT",
     "8": "GND", "9": "GND", "10": "ILIM", "11": "TS", "12": None, "13": "BAT", "14": "BAT", "15": "VSYS",
     "16": "VSYS", "17": "GND", "18": "GND", "19": "CHG_SW", "20": "CHG_SW", "21": "CHG_BTST", "22": "REGN",
     "23": "PMID", "24": None, "25": "GND"})
add("L3", "2.2uH XAL4020-222", "L4020", 32.5, 46.0, 0, "F", two("CHG_SW", "VSYS"))
add("C1", "10uF 25V", "C0805", 25.0, 48.0, 90, "F", two("PMID", "GND"))
add("C3", "10uF 25V", "C0805", 23.0, 48.0, 90, "F", two("PMID", "GND"))
add("C44", "1uF 25V", "C0603", 25.5, 52.3, 90, "F", two("VBUS", "GND"))
add("C45", "4.7uF 10V", "C0603", 28.0, 46.3, 90, "F", two("REGN", "GND"))
add("C46", "47nF", "C0603", 36.5, 46.0, 90, "F", two("CHG_BTST", "CHG_SW"))
add("C47", "22uF", "C0805", 35.0, 51.0, 90, "F", two("VSYS", "GND"))
add("C48", "22uF", "C0805", 37.0, 51.0, 90, "F", two("VSYS", "GND"))
add("C49", "10uF", "C0603", 35.0, 54.6, 90, "F", two("BAT", "GND"))
add("R3", "120R 1%", "R0603", 28.75, 57.0, 90, "F", two("ILIM", "GND"))
add("R4", "5.23k 1%", "R0603", 30.5, 57.0, 90, "F", two("REGN", "TS"))
add("R5", "30.1k 1%", "R0603", 32.25, 57.0, 90, "F", two("TS", "GND"))
add("TH1", "10k NTC NCP18XH103F03RB", "R0603", 38.0, 46.0, 90, "B", two("TS", "GND"))
add("R6", "100k", "R0603", 34.2, 58.0, 90, "F", two("CHG_ST", "+3V3"))
add("R7", "100k", "R0603", 36.0, 58.0, 90, "F", two("CHG_INT", "+3V3"))
add("C4", "10uF", "C0603", 49.5, 68.5, 90, "F", two("VSYS", "GND"))

# --- Solar harvester: BQ25504 boost + MPPT for Xunzel MS2V5025 (2.25 V Vmp). Charges BAT directly, stops at ~4.09 V.
add("U15", "BQ25504RGTR", "QFN16", 11.0, 50.0, 0, "F",
    {"1": "GND", "2": "SOL", "3": "SOL_VOC", "4": "SOL_REF", "5": "GND", "6": "SOL_OV", "7": "SOL_RDIV",
     "8": "SOL_UV", "9": "GND", "10": "GND", "11": None, "12": "GND", "13": "GND", "14": "BAT", "15": "SOL_STOR",
     "16": "SOL_LBST", "17": "GND"})
add("L4", "22uH LPS4018-223", "L4018", 11.0, 45.0, 0, "F", two("SOL_LBST", "SOL"))
add("C50", "4.7uF", "C0603", 7.0, 48.5, 90, "F", two("SOL", "GND"))
add("C51", "10nF C0G", "C0603", 7.0, 51.5, 90, "F", two("SOL_REF", "GND"))
add("C52", "4.7uF", "C0603", 15.0, 46.5, 90, "F", two("SOL_STOR", "GND"))
add("C53", "100nF", "C0603", 16.8, 46.5, 90, "F", two("SOL_STOR", "GND"))
add("C54", "10uF", "C0603", 15.0, 50.5, 90, "F", two("BAT", "GND"))
add("R35", "4.02M 1%", "R0603", 6.5, 60.0, 90, "F", two("SOL", "SOL_VOC"))
add("R36", "15.8M 1%", "R0603", 8.3, 60.0, 90, "F", two("SOL_VOC", "GND"))
add("R37", "5.23M 1%", "R0603", 10.1, 60.0, 90, "F", two("SOL_RDIV", "SOL_OV"))
add("R38", "4.42M 1%", "R0603", 11.9, 60.0, 90, "F", two("SOL_OV", "GND"))
add("R39", "5.76M 1%", "R0603", 13.7, 60.0, 90, "F", two("SOL_RDIV", "SOL_UV"))
add("R40", "4.12M 1%", "R0603", 15.5, 60.0, 90, "F", two("SOL_UV", "GND"))
add("J6", "JST PH S2B-PH-SM4-TB solar", "JSTPH2", 9.0, 74.0, 0, "B", {"1": "SOL", "2": "GND", "MP": None})
# --- Optional pouch LiPo (instead of the 18650), protected by the on-board DW01A/FS8205A
add("J7", "JST PH S2B-PH-SM4-TB pouch", "JSTPH2", 45.0, 64.0, 0, "B", {"1": "BAT", "2": "CELL_N", "MP": None})

add("U3", "TPS63802DLAR", "TPS63802", 45.0, 78.0, 0, "F",
    {"1": "EN3V3", "2": "GND", "3": "GND", "4": "FB", "5": "PG3V3", "6": "+3V3", "7": "SW2", "8": "GND",
     "9": "SW1", "10": "VSYS"})
add("L1", "0.47uH DFE201612E", "L2016", 48.6, 78.0, 90, "F", two("SW1", "SW2"))
add("C6", "10uF", "C0603", 45.0, 75.0, 0, "F", two("VSYS", "GND"))
add("C7", "22uF", "C0805", 45.0, 81.6, 0, "F", two("+3V3", "GND"))
add("C8", "22uF", "C0805", 49.0, 81.6, 0, "F", two("+3V3", "GND"))
add("R10", "511k 1%", "R0603", 41.5, 77.0, 90, "F", two("+3V3", "FB"))
add("R11", "91k 1%", "R0603", 39.8, 77.0, 90, "F", two("FB", "GND"))
add("R12", "100k", "R0603", 41.5, 80.5, 90, "F", two("PG3V3", "+3V3"))
add("R13", "1M", "R0603", 39.8, 80.5, 90, "F", two("EN3V3", "GND"))

# --- Cell protection (top side) + battery pads (bottom side)
add("U11", "DW01A", "SOT236", 45.0, 57.0, 0, "F",
    {"1": "DW_OD", "2": "DW_CS", "3": "DW_OC", "4": None, "5": "DW_VCC", "6": "CELL_N"})
add("Q3", "FS8205A", "TSSOP8", 45.0, 51.5, 0, "F",
    {"1": "FS_D", "8": "FS_D", "2": "CELL_N", "3": "CELL_N", "4": "DW_OD", "5": "DW_OC", "6": "GND", "7": "GND"})
add("R8", "100R", "R0603", 49.5, 57.0, 90, "F", two("BAT", "DW_VCC"))
add("C5", "100nF", "C0603", 41.0, 57.0, 90, "F", two("DW_VCC", "CELL_N"))
add("R9", "1k", "R0603", 38.8, 54.5, 90, "F", two("DW_CS", "GND"))
add("TP1", "BAT+ (cell top end)", "TPAD3", 26.5, 25.0, 0, "B", {"1": "BAT"})
add("TP2", "CELL- (cell bottom end)", "TPAD3", 26.5, 94.0, 0, "B", {"1": "CELL_N"})

# --- Fuel gauge
add("U4", "MAX17048G+T10", "TDFN8", 39.5, 66.0, 0, "F",
    {"1": "GND", "2": "BAT", "3": "BAT", "4": "GND", "5": "FG_ALRT", "6": "GND", "7": "I2C_SCL",
     "8": "I2C_SDA", "9": "GND", "": "GND"})
add("C9", "100nF", "C0603", 36.3, 66.0, 90, "F", two("BAT", "GND"))
add("R14", "10k", "R0603", 37.0, 61.5, 90, "F", two("FG_ALRT", "+3V3"))
add("R15", "4.7k", "R0603", 35.0, 61.5, 90, "F", two("I2C_SDA", "+3V3"))
add("R16", "4.7k", "R0603", 33.0, 61.5, 90, "F", two("I2C_SCL", "+3V3"))

# --- Barometer (left edge, next to the side vent)
add("U5", "BMP581", "BMP581", 9.0, 45.0, 0, "B",
    {"1": "+3V3", "2": "I2C_SCL", "3": "GND", "4": "I2C_SDA", "5": "GND", "6": "+3V3", "7": "BARO_INT",
     "8": "GND", "9": "GND", "10": "+3V3"})
add("C10", "100nF", "C0603", 12.6, 44.0, 90, "B", two("+3V3", "GND"))
add("C11", "100nF", "C0603", 14.4, 44.0, 90, "B", two("+3V3", "GND"))

# --- Bell
add("U7", "PAM8904EGPR", "PAM8904", 10.0, 70.0, 0, "F",
    {"1": "PZ_EN1", "2": "PZ_EN2", "3": "PZ_DIN", "4": "CN1", "5": "GND", "6": "PZ_B", "7": "PZ_A",
     "8": "CN2", "9": "CP1", "10": "PZ_VOUT", "11": "CP2", "12": "+3V3", "13": "GND"})
add("C13", "2.2uF", "C0603", 6.5, 67.0, 90, "F", two("+3V3", "GND"))
add("C14", "2.2uF 25V", "C0603", 13.5, 67.0, 90, "F", two("PZ_VOUT", "GND"))
add("C15", "1uF 25V", "C0603", 10.0, 66.5, 0, "F", two("CP1", "CN1"))
add("C16", "1uF 25V", "C0603", 10.0, 73.5, 0, "F", two("CP2", "CN2"))
add("R17", "100k", "R0603", 6.5, 72.5, 90, "F", two("PZ_DIN", "GND"))
add("BZ1", "PS1240P02BT", "PIEZO", 11.0, 57.0, 0, "B", two("PZ_A", "PZ_B"))

# --- GPS: u-blox MAX-M10S + Taoglas 18 mm patch (top side, top-right, beyond the cell end)
add("U13", "MAX-M10S-00B", "MAXM10", 26.5, 15.0, 0, "F",
    {"1": "GND", "2": "GPS_TXD", "3": "GPS_RXD", "4": None, "5": None, "6": "+3V3", "7": "VGPS",
     "8": "VGPS", "9": None, "10": "GND", "11": "GPS_RF", "12": "GND", "13": None, "14": None,
     "15": None, "16": None, "17": None, "18": None})
add("AE1", "GP.1575.18.4.A.02", "PATCH", 42.0, 12.5, 0, "F", {"1": "GPS_RF"})
add("C40", "100nF", "C0603", 21.2, 21.7, 0, "F", two("VGPS", "GND"))
add("C41", "10uF", "C0603", 21.2, 23.6, 0, "F", two("VGPS", "GND"))
add("C42", "100nF", "C0603", 24.4, 21.7, 0, "F", two("+3V3", "GND"))
add("U8", "TPS22918DBVR", "SOT236", 28.2, 24.2, 0, "F",
    {"1": "+3V3", "2": "GND", "3": "GPS_EN", "4": None, "5": "VGPS", "6": "VGPS"})
add("C17", "1uF", "C0603", 24.4, 23.9, 0, "F", two("+3V3", "GND"))
add("R18", "100k", "R0603", 32.0, 24.6, 0, "F", two("GPS_EN", "GND"))

# --- Wi-Fi: ESP32-C3-WROOM-02 (top side, top-left, antenna at the top edge)
add("U14", "ESP32-C3-WROOM-02-N4", "ESP32C3", 10.0, 13.6, 0, "F",
    {"1": "VESP", "2": "ESP_ENP", "3": None, "4": None, "5": None, "6": None, "7": "ESP_IO8",
     "8": "ESP_IO9", "9": "GND", "10": None, "11": "ESP_RXD", "12": "ESP_TXD", "13": "ESP_DM",
     "14": "ESP_DP", "15": None, "16": "ESP_IO2", "17": None, "18": None, "19": "GND"})
add("C37", "10uF", "C0603", 1.9, 21.8, 0, "F", two("VESP", "GND"))
add("C38", "100nF", "C0603", 5.1, 21.8, 0, "F", two("VESP", "GND"))
add("U9", "TPS22918DBVR", "SOT236", 8.0, 25.0, 0, "F",
    {"1": "+3V3", "2": "GND", "3": "ESP_EN", "4": None, "5": "VESP", "6": "VESP"})
add("C19", "1uF", "C0603", 4.3, 25.0, 90, "F", two("+3V3", "GND"))
add("R19", "100k", "R0603", 8.0, 28.4, 0, "F", two("ESP_EN", "GND"))
add("R27", "10k", "R0603", 12.2, 23.0, 0, "F", two("ESP_ENP", "VESP"))
add("C43", "1uF", "C0603", 12.2, 24.8, 0, "F", two("ESP_ENP", "GND"))
add("R28", "10k", "R0603", 15.4, 23.0, 0, "F", two("ESP_IO9", "VESP"))
add("R29", "10k", "R0603", 15.4, 24.8, 0, "F", two("ESP_IO8", "VESP"))
add("R30", "10k", "R0603", 15.4, 26.6, 0, "F", two("ESP_IO2", "VESP"))
for i, (n, lab) in enumerate([("VESP", "ESP 3V3"), ("GND", "GND"), ("ESP_DP", "ESP USB D+"),
                              ("ESP_DM", "ESP USB D-"), ("ESP_IO9", "ESP BOOT"), ("ESP_ENP", "ESP EN")]):
    add(f"TP{3+i}", lab, "TPAD15", 3.0 + (i % 3) * 3.2, 31.0 + (i // 3) * 3.2, 0, "B", {"1": n})

# --- Ride + map storage: Winbond W25N02KV 2 Gbit (256 MB) SPI NAND
add("U12", "W25N02KVZEIR", "WSON8", 27.0, 34.0, 0, "F",
    {"1": "FLASH_CS", "2": "FLASH_MISO", "3": "FLASH_WP", "4": "GND", "5": "EPD_MOSI", "6": "EPD_SCK",
     "7": "FLASH_HOLD", "8": "+3V3", "9": "GND", "": None})
add("C39", "100nF", "C0603", 33.0, 31.5, 90, "F", two("+3V3", "GND"))
add("R25", "10k", "R0603", 33.0, 35.0, 90, "F", two("FLASH_WP", "+3V3"))
add("R26", "10k", "R0603", 34.8, 35.0, 90, "F", two("FLASH_HOLD", "+3V3"))
add("R31", "10k", "R0603", 34.8, 31.5, 90, "F", two("FLASH_CS", "+3V3"))

# --- Mounting holes
for i, (x, y) in enumerate([(2.5, 40.0), (50.5, 40.0), (2.5, 64.0)]):
    add(f"H{1+i}", "M2", "HOLE", x, y, 0, "F", {})

# ---------------------------------------------------------------- build
def load_fp(key):
    if key in CUSTOM:
        return CUSTOM[key]()
    lib, name = LIB[key]
    f = pcbnew.FootprintLoad(os.path.join(FP, lib + ".pretty"), name)
    if f is None:
        raise RuntimeError(f"footprint not found {lib}:{name}")
    return f

unknown_pads = []
PAD_ALIAS = {"SH": "S1"}  # KiCad 10 library renamed USB-C shield pads S1 -> SH
def trim_skrt(f):
    """Alps SKRTLAE010 library land pattern leaves ~0.07 mm from the peg NPTHs (x=+-2.12, d=0.9)
    to pads 1 and MP. Trim those pad edges so hole-to-copper is >= 0.25 mm (KiCad 10 DRC flags it)."""
    for p in f.Pads():
        x, y = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
        sgn = 1 if x > 0 else -1
        if p.GetNumber() == "1":       # 0.75 x 1.8 at x=+-1.23: narrow 0.2 mm on the hole side
            p.SetSize(VECTOR2I(MM(0.55), p.GetSize().y)); p.SetPosition(VECTOR2I(MM(x - sgn * 0.1), MM(y)))
        elif p.GetNumber() == "MP":    # 1.3 x 0.9 at y=1.05: trim 0.1 mm off the top edge
            p.SetSize(VECTOR2I(p.GetSize().x, MM(0.8))); p.SetPosition(VECTOR2I(MM(x), MM(y + 0.05)))

for c in C:
    f = load_fp(c["fp"])
    if c["fp"] == "SIDEBTN":
        trim_skrt(f)
    f.SetReference(c["ref"]); f.SetValue(c["val"])
    board.Add(f)
    f.SetPosition(VECTOR2I(MM(OX + c["x"]), MM(OY + c["y"])))
    f.SetOrientationDegrees(c["rot"])
    if c["side"] == "B":
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    padnames = {PAD_ALIAS.get(p.GetNumber(), p.GetNumber()) for p in f.Pads()}
    for pn, nn in c["pads"].items():
        if pn not in padnames:
            unknown_pads.append((c["ref"], pn))
    for p in f.Pads():
        nn = c["pads"].get(PAD_ALIAS.get(p.GetNumber(), p.GetNumber()))
        if nn:
            p.SetNet(net(nn))
        if c["ref"] == "J1" and p.GetNumber() in ("S1", "SH"):
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
if unknown_pads:
    print("UNKNOWN PADS:", unknown_pads); sys.exit(1)

# board outline
def edge(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(VECTOR2I(MM(OX + x0), MM(OY + y0))); s.SetEnd(VECTOR2I(MM(OX + x1), MM(OY + y1))); s.SetWidth(MM(0.1))
    board.Add(s)
edge(0, 0, W, 0); edge(W, 0, W, H); edge(W, H, 0, H); edge(0, H, 0, 0)

# display outline + cell keep-out drawn on user layers for reference
def user_rect(layer, x0, y0, x1, y1, text=None):
    for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
        s.SetStart(VECTOR2I(MM(OX + a[0]), MM(OY + a[1]))); s.SetEnd(VECTOR2I(MM(OX + b[0]), MM(OY + b[1]))); s.SetWidth(MM(0.15))
        board.Add(s)
    if text:
        t = pcbnew.PCB_TEXT(board); t.SetText(text); t.SetLayer(layer)
        t.SetPosition(VECTOR2I(MM(OX + (x0 + x1) / 2), MM(OY + (y0 + y1) / 2)))
        t.SetTextSize(VECTOR2I(MM(1.2), MM(1.2))); board.Add(t)
user_rect(pcbnew.Dwgs_User, 0, 0, W, DISP_H, "DISPLAY (top side)")
user_rect(pcbnew.Cmts_User, 17.2, 27.0, 35.8, 93.0, "18650 (bottom side)")
user_rect(pcbnew.Dwgs_User, 33.0, 3.5, 51.0, 21.5, "GPS PATCH 4 mm tall")

# copper zones: In1 = GND, In2 = +3V3, B.Cu = GND pour
def zone(layer, netname, prio=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(net(netname)); z.SetAssignedPriority(prio)
    z.SetMinThickness(MM(0.2)); z.SetLocalClearance(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)]:
        ol.Append(MM(OX + x), MM(OY + y))
    board.Add(z)
zone(pcbnew.In1_Cu, "GND")
zone(pcbnew.In2_Cu, "+3V3")
zone(pcbnew.B_Cu, "GND")

def zone_rect(layer, netname, x0, y0, x1, y1, prio):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(net(netname)); z.SetAssignedPriority(prio)
    z.SetMinThickness(MM(0.2)); z.SetLocalClearance(MM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
        ol.Append(MM(OX + x), MM(OY + y))
    board.Add(z)
zone_rect(pcbnew.F_Cu, "GND", 32.0, 2.5, 52.7, 22.5, 2)      # patch ground plane (top)
zone_rect(pcbnew.In2_Cu, "GND", 27.0, 0.3, 52.7, 22.0, 2)    # solid GND reference for the RF feed

# GND stitching vias around the patch
for (x, y) in [(33.0, 23.2), (37.0, 23.2), (41.0, 23.2), (45.0, 23.2), (49.0, 23.2), (52.0, 20.0),
               (52.0, 14.0), (52.0, 8.0), (52.0, 3.0), (47.0, 2.0), (41.0, 2.0), (35.0, 2.0)]:
    v = pcbnew.PCB_VIA(board); v.SetPosition(VECTOR2I(MM(OX + x), MM(OY + y)))
    v.SetWidth(MM(0.5)); v.SetDrill(MM(0.25)); v.SetNet(net("GND")); board.Add(v)

# GPS RF feed, hand-routed: MAX pin 11 -> via -> bottom-layer 50-ohm line -> patch feed pad
RFW = 0.36   # VERIFY with JLCPCB impedance calculator for the chosen 4-layer stack-up
def trk(layer, pts, netname, w):
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board); t.SetLayer(layer); t.SetWidth(MM(w)); t.SetNet(net(netname))
        t.SetStart(VECTOR2I(MM(OX + a[0]), MM(OY + a[1]))); t.SetEnd(VECTOR2I(MM(OX + b[0]), MM(OY + b[1])))
        t.SetLocked(True); board.Add(t)
u13 = board.FindFootprintByReference("U13"); ae1 = board.FindFootprintByReference("AE1")
p11 = [p for p in u13.Pads() if p.GetNumber() == "11"][0].GetPosition()
pf = [p for p in ae1.Pads() if p.GetNumber() == "1"][0].GetPosition()
p11 = (pcbnew.ToMM(p11.x) - OX, pcbnew.ToMM(p11.y) - OY); pf = (pcbnew.ToMM(pf.x) - OX, pcbnew.ToMM(pf.y) - OY)
vpos = (p11[0] + 1.2, p11[1])
trk(pcbnew.F_Cu, [p11, vpos], "GPS_RF", RFW)
v = pcbnew.PCB_VIA(board); v.SetPosition(VECTOR2I(MM(OX + vpos[0]), MM(OY + vpos[1])))
v.SetWidth(MM(0.5)); v.SetDrill(MM(0.25)); v.SetNet(net("GPS_RF")); v.SetLocked(True); board.Add(v)
trk(pcbnew.B_Cu, [vpos, (pf[0], vpos[1]), (pf[0], pf[1] + 1.15)], "GPS_RF", RFW)

# design rules + net classes
ds.m_CopperEdgeClearance = MM(0.3)
ds.m_TrackMinWidth = MM(0.127)
ds.m_MinClearance = MM(0.127)
ds.m_ViasMinSize = MM(0.45)
ds.m_MinThroughDrill = MM(0.2)
ns = ds.m_NetSettings
dflt = ns.GetDefaultNetclass()
dflt.SetTrackWidth(MM(0.15)); dflt.SetClearance(MM(0.13)); dflt.SetViaDiameter(MM(0.5)); dflt.SetViaDrill(MM(0.25))
pwr = pcbnew.NETCLASS("Power")
pwr.SetTrackWidth(MM(0.35)); pwr.SetClearance(MM(0.15)); pwr.SetViaDiameter(MM(0.6)); pwr.SetViaDrill(MM(0.3))
ns.SetNetclass("Power", pwr)
for n in ["GND", "+3V3", "VESP", "VGPS", "SW1", "SW2", "EPD_SW", "FL_A", "FL_K", "SOL", "SOL_LBST", "SOL_STOR"]:
    ns.SetNetclassPatternAssignment(n, "Power")
hic = pcbnew.NETCLASS("HiCur")  # 3 A charge path
hic.SetTrackWidth(MM(0.6)); hic.SetClearance(MM(0.15)); hic.SetViaDiameter(MM(0.8)); hic.SetViaDrill(MM(0.4))
ns.SetNetclass("HiCur", hic)
for n in ["VBUS", "PMID", "CHG_SW", "VSYS", "BAT", "CELL_N", "FS_D"]:
    ns.SetNetclassPatternAssignment(n, "HiCur")

board.BuildListOfNets()
pcbnew.SaveBoard(OUT, board)
json.dump({c["ref"]: {k: c[k] for k in ("val", "fp", "x", "y", "rot", "side")} for c in C},
          open(os.path.join(os.path.dirname(OUT), "placement.json"), "w"), indent=1)
print("saved", OUT, "components", len(C), "nets", len(nets))