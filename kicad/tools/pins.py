import re,os,sys,pcbnew
K=os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\9.0\share\kicad")
def sym(lib,name):
    t=open(os.path.join(K,"symbols",lib+".kicad_sym"),encoding="utf-8").read()
    i=t.find(f'(symbol "{name}"'); seg=t[i:]; j=seg.find('\n\t(symbol "',10); seg=seg[:j]
    ext=re.search(r'\(extends "([^"]+)"\)',seg)
    if ext: print(name,"extends",ext.group(1)); return sym(lib,ext.group(1))
    pins=re.findall(r'\(pin (\w+) \w+.*?\(name "([^"]*)".*?\(number "([^"]*)"',seg,re.S)
    print(name, sorted([(n,nm,ty) for ty,nm,n in pins],key=lambda x:int(x[0]) if x[0].isdigit() else 999))
sym("RF_GPS","MAX-M10S")
t=open(os.path.join(K,"symbols","RF_Module.kicad_sym"),encoding="utf-8").read()
print(sorted(set(re.findall(r'symbol "(ESP32-C3[^"_]*)"',t))))
sym("RF_Module","ESP32-C3-WROOM-02")
for lib,name in [("RF_GPS","ublox_MAX"),("RF_Module","ESP32-C3-WROOM-02")]:
    f=pcbnew.FootprintLoad(os.path.join(K,"footprints",lib+".pretty"),name)
    print(name,[(p.GetNumber(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2)) for p in f.Pads()])
    for z in f.Zones():
        bb=z.GetBoundingBox(); print("  keepout",pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight()))
    cy=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayerName()=="F.CrtYd"]
    print("  crtyd",min(pcbnew.ToMM(b.GetX()) for b in cy),min(pcbnew.ToMM(b.GetY()) for b in cy),max(pcbnew.ToMM(b.GetRight()) for b in cy),max(pcbnew.ToMM(b.GetBottom()) for b in cy))
