import pcbnew,os,sys
FP=os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\9.0\share\kicad\footprints")
for lib,name in [a.split(":") for a in sys.argv[1:]]:
    f=pcbnew.FootprintLoad(os.path.join(FP,lib+".pretty"),name)
    print("==",name)
    for p in f.Pads(): print("  pad",p.GetNumber(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2),round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2))
    for z in f.Zones():
        bb=z.GetBoundingBox(); print("  keepout",[round(pcbnew.ToMM(v),2) for v in (bb.GetX(),bb.GetY(),bb.GetRight(),bb.GetBottom())])
    bbs=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayerName() in("F.CrtYd","F.Fab")]
    if bbs: print("  extent",[round(v,2) for v in (min(pcbnew.ToMM(b.GetX()) for b in bbs),min(pcbnew.ToMM(b.GetY()) for b in bbs),max(pcbnew.ToMM(b.GetRight()) for b in bbs),max(pcbnew.ToMM(b.GetBottom()) for b in bbs))])
