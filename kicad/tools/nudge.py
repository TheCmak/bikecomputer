import pcbnew, sys
OX, OY = 100.0, 50.0
b = pcbnew.LoadBoard(sys.argv[1])
M = pcbnew.FromMM
def at(p, x, y): return abs(pcbnew.ToMM(p.x) - OX - x) < 0.002 and abs(pcbnew.ToMM(p.y) - OY - y) < 0.002
moves = {"BARO_INT": [((0.994, 98.398), (1.07, 98.398)), ((0.994, 64.704), (1.07, 64.704))],
         "PZ_EN2": [((0.6, 75.38), (0.555, 75.38))]}
for t in [x for x in b.GetTracks()]:
    for (ox, oy), (nx, ny) in moves.get(t.GetNetname(), []):
        new = pcbnew.VECTOR2I(M(OX + nx), M(OY + ny))
        if t.GetClass() == "PCB_VIA":
            if at(t.GetPosition(), ox, oy): t.SetPosition(new)
        else:
            if at(t.GetStart(), ox, oy): t.SetStart(new)
            if at(t.GetEnd(), ox, oy): t.SetEnd(new)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
print("done")
