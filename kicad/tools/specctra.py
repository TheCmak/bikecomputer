import pcbnew, sys, os
brd, op, f = sys.argv[1], sys.argv[2], sys.argv[3]
b = pcbnew.LoadBoard(brd)
if op == "export":
    print("export", pcbnew.ExportSpecctraDSN(b, f))
elif op == "import":
    ok = pcbnew.ImportSpecctraSES(b, f)
    print("import", ok)
    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    out = sys.argv[4] if len(sys.argv) > 4 else brd
    pcbnew.SaveBoard(out, b)
    print("saved", out, "tracks", len(b.GetTracks()))
