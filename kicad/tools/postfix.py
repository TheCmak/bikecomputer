import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1])
d = json.load(open(sys.argv[2], encoding="utf-8"))
OX, OY, W, H = 100.0, 50.0, 53.0, 115.0
# 1) starved thermals -> solid connection on those pads
for v in d["violations"]:
    if v["type"] != "starved_thermal":
        continue
    for it in v["items"]:
        desc = it["description"]
        if desc.startswith("Pad "):
            num = desc.split()[1]; ref = desc.split(" of ")[1].split()[0]
            f = b.FindFootprintByReference(ref)
            for p in [q for q in f.Pads()]:
                if p.GetNumber() == num:
                    p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                    print("full zone connection", ref, num)
# 2) vias closer than 0.3 mm to the edge: pull them inward together with their track ends
lim = 0.3
for t in [x for x in b.GetTracks()]:
    if t.GetClass() != "PCB_VIA":
        continue
    x, y = pcbnew.ToMM(t.GetPosition().x) - OX, pcbnew.ToMM(t.GetPosition().y) - OY
    r = pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2
    nx = min(max(x, lim + r + 0.05), W - lim - r - 0.05)
    ny = min(max(y, lim + r + 0.05), H - lim - r - 0.05)
    if (nx, ny) != (x, y):
        old = t.GetPosition(); new = pcbnew.VECTOR2I(pcbnew.FromMM(OX + nx), pcbnew.FromMM(OY + ny))
        for tr in [z for z in b.GetTracks()]:
            if tr.GetClass() == "PCB_TRACK" and tr.GetNetCode() == t.GetNetCode():
                if tr.GetStart() == old: tr.SetStart(new)
                if tr.GetEnd() == old: tr.SetEnd(new)
        t.SetPosition(new)
        print("moved via", t.GetNetname(), (round(x, 2), round(y, 2)), "->", (round(nx, 2), round(ny, 2)))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
