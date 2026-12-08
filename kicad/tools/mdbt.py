import pcbnew, os
FP=os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\9.0\share\kicad\footprints")
for lib,name in [("RF_Module","Raytac_MDBT50Q"),("Connector_FFC-FPC","Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal"),("Connector_USB","USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"),("Button_Switch_SMD","SW_SPDT_CK_JS102011SAQN")]:
    f=pcbnew.FootprintLoad(os.path.join(FP,lib+".pretty"),name)
    ys=[pcbnew.ToMM(p.GetPosition().y) for p in f.Pads()]; xs=[pcbnew.ToMM(p.GetPosition().x) for p in f.Pads()]
    print(name,"pad x",min(xs),max(xs),"y",min(ys),max(ys))
    for p in list(f.Pads())[:4]+list(f.Pads())[-3:]: print("  ",p.GetNumber(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2))
    for z in f.Zones(): 
        bb=z.GetBoundingBox(); print("  zone/keepout", pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight()))
    for g in f.GraphicalItems():
        if g.GetLayerName() in ("F.CrtYd","F.Fab") :
            bb=g.GetBoundingBox(); 
    cy=[g for g in f.GraphicalItems() if g.GetLayerName()=="F.CrtYd"]
    if cy:
        import functools
        bbs=[g.GetBoundingBox() for g in cy]
        x0=min(pcbnew.ToMM(b.GetX()) for b in bbs); y0=min(pcbnew.ToMM(b.GetY()) for b in bbs)
        x1=max(pcbnew.ToMM(b.GetRight()) for b in bbs); y1=max(pcbnew.ToMM(b.GetBottom()) for b in bbs)
        print("  courtyard",x0,y0,x1,y1)
