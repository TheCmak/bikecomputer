import pcbnew, sys
OX, OY = 100.0, 50.0
b = pcbnew.LoadBoard(sys.argv[1])
ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = pcbnew.FromMM(0.3)      # JLCPCB minimum is 0.3 mm (routed edge)
# shrink the In2 RF ground island so the +3V3 vias west of the GPS reach the 3V3 plane
for z in b.Zones():
    if [b.GetLayerName(l) for l in z.GetLayerSet().Seq()] == ["In2.Cu"] and z.GetNetname() == "GND":
        ol = z.Outline(); ol.RemoveAllContours(); ol.NewOutline()
        for (x, y) in [(27.0, 0.3), (52.7, 0.3), (52.7, 22.0), (27.0, 22.0)]:
            ol.Append(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
        print("In2 RF GND island resized")
# USB-C shell: solid connection to the bottom GND pour
j1 = b.FindFootprintByReference("J1")
for p in j1.Pads():
    if p.GetNumber() == "S1":
        p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
print("saved")
