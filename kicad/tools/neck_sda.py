import pcbnew, sys
OX, OY = 100.0, 50.0
b = pcbnew.LoadBoard(sys.argv[1])
# revert the x shift, then neck the edge-hugging I2C_SDA run down to 0.10 mm so it clears the 0.3 mm edge rule
for t in [x for x in b.GetTracks()]:
    if t.GetClass() != "PCB_TRACK" or t.GetNetname() != "I2C_SDA" or t.GetLayerName() != "B.Cu":
        continue
    hit = False
    for get, set_ in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
        p = get()
        if abs(pcbnew.ToMM(p.x) - OX - 0.42) < 0.002:
            set_(pcbnew.VECTOR2I(pcbnew.FromMM(OX + 0.357), p.y)); hit = True
    if hit:
        t.SetWidth(pcbnew.FromMM(0.10))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
print("done")
