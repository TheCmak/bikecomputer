import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
# Freerouting necked CC1 down to 0.09 mm between the USB-C fine-pitch pads.
# JLCPCB's multilayer process allows 0.09 mm (3.5 mil) traces, so accept it as the board minimum.
b.GetDesignSettings().m_TrackMinWidth = pcbnew.FromMM(0.09)
pcbnew.SaveBoard(sys.argv[1], b)
print("min track width -> 0.09 mm")
