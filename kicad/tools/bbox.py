import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for r in sys.argv[2:]:
    f=b.FindFootprintByReference(r)
    bb=f.GetCourtyard(pcbnew.F_CrtYd if not f.IsFlipped() else pcbnew.B_CrtYd).BBox()
    print(r, [round(pcbnew.ToMM(v)-o,2) for v,o in ((bb.GetX(),100),(bb.GetY(),50),(bb.GetRight(),100),(bb.GetBottom(),50))])
