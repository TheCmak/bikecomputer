import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
OX, OY = 100.0, 50.0
ds = b.GetDesignSettings()
print("edge clearance setting", pcbnew.ToMM(ds.m_CopperEdgeClearance))
W, H = 53.0, 115.0
def edist(x, y):
    return min(x - OX, OX + W - x, y - OY, OY + H - y)
for t in b.GetTracks():
    if t.GetNetname() in ("I2C_SDA", "PZ_EN2", "SWDCLK") and t.GetClass() == "PCB_TRACK":
        for p in (t.GetStart(), t.GetEnd()):
            d = edist(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)) - pcbnew.ToMM(t.GetWidth()) / 2
            if d < 0.5:
                print(t.GetNetname(), t.GetLayerName(), round(pcbnew.ToMM(p.x) - OX, 2), round(pcbnew.ToMM(p.y) - OY, 2), "edge gap", round(d, 3))
for t in b.GetTracks():
    if t.GetNetname() == "+3V3" and t.GetClass() == "PCB_VIA":
        x, y = pcbnew.ToMM(t.GetPosition().x) - OX, pcbnew.ToMM(t.GetPosition().y) - OY
        if y < 30 and x > 18:
            print("3V3 via", round(x, 2), round(y, 2))
