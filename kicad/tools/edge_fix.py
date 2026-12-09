"""Post-route fix-ups for KiCad 10 routes.
usage: edge_fix.py board.kicad_pcb NET LAYER X_OLD X_NEW WIDTH_MM
Moves every track end of NET on LAYER at x == X_OLD (board-local mm) to X_NEW and sets those
segments to WIDTH_MM. Used when Freerouting hugs the left/right board edge (copper_edge_clearance).
"""
import pcbnew, sys
OX = 100.0
b = pcbnew.LoadBoard(sys.argv[1])
net, layer, x_old, x_new, w = sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
n = 0
for t in list(b.GetTracks()):
    if t.GetClass() != "PCB_TRACK" or t.GetNetname() != net or t.GetLayerName() != layer:
        continue
    hit = False
    for get, set_ in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
        p = get()
        if abs(pcbnew.ToMM(p.x) - OX - x_old) < 0.002:
            set_(pcbnew.VECTOR2I(pcbnew.FromMM(OX + x_new), p.y)); hit = True; n += 1
    if hit:
        t.SetWidth(pcbnew.FromMM(w))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
print("moved", n, "ends of", net, "x", x_old, "->", x_new, "width", w)
