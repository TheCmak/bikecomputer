import pcbnew, sys
OX, OY = 100.0, 50.0
b = pcbnew.LoadBoard(sys.argv[1])
net, layer, x_old, x_new = sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
n = 0
for t in [x for x in b.GetTracks()]:
    if t.GetClass() != "PCB_TRACK" or t.GetNetname() != net or t.GetLayerName() != layer:
        continue
    for get, set_ in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
        p = get()
        if abs(pcbnew.ToMM(p.x) - OX - x_old) < 0.002:
            set_(pcbnew.VECTOR2I(pcbnew.FromMM(OX + x_new), p.y)); n += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
print("moved", n, "track ends of", net, "from x", x_old, "to", x_new)
