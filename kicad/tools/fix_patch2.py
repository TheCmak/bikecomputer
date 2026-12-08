import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
ae = b.FindFootprintByReference("AE1")
pads = [p for p in ae.Pads()]
feed = [p for p in pads if p.GetNumber() == "1"][0]
npth = [p for p in pads if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]
feed.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
feed.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
feed.SetDrillSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.1), pcbnew.FromMM(1.1)))
feed.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(2.2), pcbnew.FromMM(2.2)))
feed.SetLayerSet(pcbnew.PAD.PTHMask())
for p in npth:
    ae.Remove(p)
print("AE1 feed -> plated through hole 1.1 mm, 2.2 mm pad; removed", len(npth), "NPTH")
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
