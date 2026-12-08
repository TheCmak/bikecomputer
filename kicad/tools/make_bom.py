import json, csv, collections, os
here = os.path.dirname(os.path.abspath(__file__))
pl = json.load(open(os.path.join(here, "..", "placement.json")))
FX = 1.40
# value -> (MPN, Digi-Key PN, unit price CAD, price status, side override note)
M = {
 "MDBT50Q-1MV2": ("MDBT50Q-1MV2", "3271-MDBT50Q-1MV2-ND", 6.50 * FX, "est (6.50 USD)"),
 "ESP32-C3-WROOM-02-N4": ("ESP32-C3-WROOM-02-N4", "1965-ESP32-C3-WROOM-02-N4CT-ND", 5.35, "CAD, 5,108 stock"),
 "MAX-M10S-00B": ("MAX-M10S-00B", "672-MAX-M10S-00BCT-ND", 11.15 * FX, "est (11.15 USD) - Digi-Key showed 0 stock"),
 "GP.1575.18.4.A.02": ("GP.1575.18.4.A.02", "931-1181-ND", 5.00 * FX, "est (5.00 USD); VERIFY DK PN"),
 "W25N02KVZEIR": ("W25N02KVZEIR", "256-W25N02KVZEIRTRCT-ND", 24.38 * FX, "est (24.38, currency not shown)"),
 "BQ25895RTWR": ("BQ25895RTWR", "296-BQ25895RTWRCT-ND", 5.50, "est; 5 A I2C switching charger"),
 "BQ25504RGTR": ("BQ25504RGTR", "296-BQ25504RGTRCT-ND", 6.50, "est; solar boost harvester"),
 "2.2uH XAL4020-222": ("XAL4020-222MEC", "", 2.20, "est; Isat >= 4.5 A"),
 "22uH LPS4018-223": ("LPS4018-223MRC", "", 1.60, "est"),
 "10k NTC NCP18XH103F03RB": ("NCP18XH103F03RB", "490-4801-1-ND", 0.15, "est; bottom side, touch cell"),
 "JST PH S2B-PH-SM4-TB solar": ("S2B-PH-SM4-TB(LF)(SN)", "455-1749-1-ND", 0.75, "est; bottom side"),
 "JST PH S2B-PH-SM4-TB pouch": ("S2B-PH-SM4-TB(LF)(SN)", "455-1749-1-ND", 0.75, "est; bottom side, 2 A max"),
 "TPS63802DLAR": ("TPS63802DLAR", "", 5.38, "CAD"),
 "0.47uH DFE201612E": ("DFE201612E-R47M=P2", "490-DFE201612E-R47M=P2CT-ND", 0.40, "CAD"),
 "MAX17048G+T10": ("MAX17048G+T10", "", 7.30, "CAD"),
 "BMP581": ("BMP581", "", 5.30, "CAD"),
 "VEML7700": ("VEML7700-TR", "VEML7700CT-ND", 2.28, "CAD"),
 "PAM8904EGPR": ("PAM8904EGPR", "", 1.42, "CAD"),
 "TPS22918DBVR": ("TPS22918DBVR", "296-46278-1-ND", 0.93, "CAD"),
 "Si1308EDL": ("SI1308EDL-T1-GE3", "SI1308EDL-T1-GE3CT-ND", 0.60, "est"),
 "MBR0530": ("MBR0530T1G", "MBR0530T1GOSCT-ND", 0.40, "est"),
 "10uH NR3015": ("NR3015T100M", "", 0.50, "est; footprint is Taiyo Yuden NR30xx - VERIFY Isat >= 1 A"),
 "32.768kHz FC-135": ("FC-135 32.7680KA-A3", "SE2413CT-ND", 4.21, "CAD"),
 "124019772112A IP68": ("124019772112A", "664-124019772112ACT-ND", 3.49, "CAD, IP68, 27,598 stock"),
 "USBLC6-2SC6": ("USBLC6-2SC6", "", 0.80, "CAD"),
 "FH12-24S-0.5SH(55)": ("FH12-24S-0.5SH(55)", "", 3.82, "CAD"),
 "FH12-6S-0.5SH(55) front light": ("FH12-6S-0.5SH(55)", "", 3.04, "CAD"),
 "FH12-6S-0.5SH(55) touch": ("FH12-6S-0.5SH(55)", "", 3.04, "CAD"),
 "SKRTLAE010 power": ("SKRTLAE010", "", 0.60, "est; side-push, sealing by housing membrane"),
 "BAT54C": ("BAT54C", "", 0.20, "est"),
 "PTS810": ("PTS810 SJM 250 SMTR LFS", "", 0.40, "est; footprint changed from PTS526 to PTS810"),
 "PS1240P02BT": ("PS1240P02BT", "445-2525-1-ND", 1.22, "CAD"),
 "DW01A": ("DW01A", "LCSC C351410", 0.10, "LCSC"),
 "FS8205A": ("FS8205A", "LCSC C32254", 0.15, "LCSC"),
 "SWD 2x5 1.27": ("FTSH-105-01-L-DV-K (or equiv.)", "", 3.00, "est; optional, can pogo-probe"),
}
groups = collections.OrderedDict()
for ref, c in pl.items():
    if c["fp"] in ("TPAD", "TPAD3", "TPAD15", "HOLE"):
        continue
    key = c["val"]
    if c["fp"] in ("C0603", "C0805", "R0603", "R0805"):
        key = f'{c["val"]} {c["fp"][-4:]}'
    g = groups.setdefault(key, {"refs": [], "fp": c["fp"], "side": set(), "val": c["val"]})
    g["refs"].append(ref); g["side"].add("Top" if c["side"] == "F" else "Bottom")
rows, total = [], 0.0
for key, g in groups.items():
    q = len(g["refs"])
    if g["val"] in M:
        mpn, dk, up, st = M[g["val"]]
    else:
        mpn, dk = f'generic {key}', ""
        up = 0.05 if g["fp"].startswith("R") else 0.10
        st = "est passive"
    total += up * q
    rows.append([" ".join(sorted(g["refs"], key=lambda r: (r.rstrip("0123456789"), int("".join(ch for ch in r if ch.isdigit()) or 0)))),
                 q, g["val"], mpn, dk, g["fp"], "/".join(sorted(g["side"])), f"{up:.2f}", f"{up*q:.2f}", st])
rows.sort(key=lambda r: (r[5] in ("C0603", "C0805", "R0603", "R0805"), r[0]))
extra = [["SOLAR", 1, "Xunzel MS2V5025", "MS2V5025", "3362-MS2V5025-ND", "-", "-", "9.00", "9.00", "est; Digi-Key Marketplace"],
         ["DISP", 1, "GDEY037T03-FT21", "GDEY037T03-FT21", "buy-lcd.com", "-", "-", "24.00", "24.00", "est (16.91 USD) + shipping"],
         ["CELL", 1, "Molicel INR-18650-P30B", "INR18650-P30B", "local vape/ebike shops", "-", "-", "7.00", "7.00", "est CAD; 3 A std charge rated"],
         ["BT+/BT-", 2, "Keystone 5226 / 5201", "5226 / 5201", "36-5226-ND / 36-5201-ND", "housing", "-", "0.33", "0.65", "partly est"],
         ["VENT1", 1, "VT-BPQ01BK-NO8001", "VT-BPQ01BK-NO8001", "1754-VT-BPQ01BK-NO8001-ND", "housing", "-", "5.00", "5.00", "est"],
         ["PCB", 1, "53x115 4-layer ENIG + stencil", "JLCPCB", "", "-", "-", "15.00", "15.00", "est (per board of 5)"]]
for e in extra:
    total += float(e[8])
out = os.path.join(here, "..", "..", "bom-mainboard.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Refs", "Qty", "Value", "MPN", "Digi-Key PN / source", "Footprint", "Side", "Unit CAD", "Ext CAD", "Price status"])
    w.writerows(rows + extra)
    w.writerow(["TOTAL", "", "", "", "", "", "", "", f"{total:.2f}", "per board, before tax/shipping"])
cart = os.path.join(here, "..", "..", "digikey-cart-mainboard.csv")
with open(cart, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["Quantity", "Part Number", "Customer Reference"])
    for r in rows:
        pn = r[4] if r[4] and not r[4].startswith("LCSC") else ("" if r[3].startswith("generic") or r[4].startswith("LCSC") else r[3])
        if pn:
            w.writerow([r[1], pn, r[0][:40]])
    w.writerow([1, "36-5226-ND", "BT+"]); w.writerow([1, "36-5201-ND", "BT-"]); w.writerow([1, "1754-VT-BPQ01BK-NO8001-ND", "VENT1"])
print("rows", len(rows), "total CAD", round(total, 2))
for r in rows: print(r[1], r[2], "|", r[3], "|", r[6], "|", r[8])
