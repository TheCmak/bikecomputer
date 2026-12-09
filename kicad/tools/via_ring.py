"""Shrink the drill of vias whose annular ring is below the board minimum (Freerouting can emit a
small padstack with a net-class drill). usage: via_ring.py board.kicad_pcb [min_ring_mm=0.1]"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
ring = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
for v in b.GetTracks():
    if v.GetClass() != "PCB_VIA":
        continue
    d, dr = pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)), pcbnew.ToMM(v.GetDrillValue())
    if (d - dr) / 2 < ring - 1e-6:
        nd = round(d - 2 * ring - 0.05, 2)
        v.SetDrill(pcbnew.FromMM(nd))
        print("via", v.GetNetname(), "dia", d, "drill", dr, "->", nd)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
