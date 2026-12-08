import pcbnew, os
FP = os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\9.0\share\kicad\footprints")
items = [
 ("RF_Module","Raytac_MDBT50Q"),
 ("Package_DFN_QFN","VQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm"),
 ("Package_DFN_QFN","TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm"),
 ("Connector_USB","USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"),
 ("Connector_FFC-FPC","Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal"),
 ("Connector_FFC-FPC","Hirose_FH12-6S-0.5SH_1x06-1MP_P0.50mm_Horizontal"),
 ("Button_Switch_SMD","SW_SPDT_CK_JS102011SAQN"),
 ("Button_Switch_SMD","SW_SPST_PTS810"),
 ("Buzzer_Beeper","Buzzer_TDK_PS1240P02BT_D12.2mm_H6.5mm"),
 ("Crystal","Crystal_SMD_3215-2Pin_3.2x1.5mm"),
 ("Connector_PinHeader_1.27mm","PinHeader_2x05_P1.27mm_Vertical_SMD"),
 ("Package_TO_SOT_SMD","SOT-23-6"),("Package_TO_SOT_SMD","SOT-323_SC-70"),
 ("Diode_SMD","D_SOD-123"),("Package_SO","TSSOP-8_4.4x3mm_P0.65mm"),
 ("Inductor_SMD","L_Murata_DFE201610P"),("Inductor_SMD","L_Taiyo-Yuden_NR-30xx"),
]
for lib,name in items:
    f = pcbnew.FootprintLoad(os.path.join(FP, lib+".pretty"), name)
    pads = sorted({p.GetNumber() for p in f.Pads()}, key=lambda s:(len(s),s))
    bb = f.GetBoundingBox(False, False)
    print(f"{name}: {len(f.Pads())} pads, uniq={pads}  bbox={pcbnew.ToMM(bb.GetWidth()):.1f}x{pcbnew.ToMM(bb.GetHeight()):.1f}")
