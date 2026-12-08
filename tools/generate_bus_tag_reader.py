#!/usr/bin/env python3
"""Rebuild the Bus Tag Reader schematic and PCB placement/net manifest.

Only devices/bus-tag-reader/kicad/ is written. Stable UUIDs keep generated diffs
reviewable. The component table below is the electrical source for this new
device; it does not change the existing USB Tag Reader.

This is a prototype design, not a claim of measured bus compatibility. Review
the connector pin assignment and component datasheets before manufacturing.
"""
from __future__ import annotations

import json
import csv
import math
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "devices/bus-tag-reader/kicad"
NS = uuid.UUID("559db3cc-839f-4c22-aa7d-c51f6a8089f2")
PROJECT = "bus-tag-reader"
ROOT_ID = str(uuid.uuid5(NS, PROJECT))
PARTS: list[dict] = []


def uid(s):
    return str(uuid.uuid5(NS, s))


def q(s):
    return json.dumps(str(s), ensure_ascii=False)


def n(v):
    return f"{float(v):.4f}".rstrip("0").rstrip(".") or "0"


def effects(size=1.27, justify=""):
    return f"(effects (font (size {size} {size})){(' (justify ' + justify + ')') if justify else ''})"


def prop(name, value, x=0, y=0, hidden=True):
    return f"(property {q(name)} {q(value)} (at {n(x)} {n(y)} 0){' (hide yes)' if hidden else ''} {effects()})"


def part(ref, value, sheet, xy, footprint, pins, *, kind="block", names=None,
         types=None, right=(), datasheet="", vmax="", imax="", note="", dnp=False):
    p = dict(ref=ref, value=value, sheet=sheet, xy=[round(v/1.27)*1.27 for v in xy], footprint=footprint,
             pins={str(k): v for k, v in pins.items()}, kind=kind,
             names={str(k): v for k, v in (names or {}).items()},
             types={str(k): v for k, v in (types or {}).items()},
             right=[str(k) for k in right], datasheet=datasheet, vmax=vmax,
             imax=imax, note=note, dnp=dnp, uuid=uid("part:" + ref))
    PARTS.append(p)
    return p


RFP = "Resistor_SMD:R_0603_1608Metric"
CFP = "Capacitor_SMD:C_0603_1608Metric"
CFP1210 = "Capacitor_SMD:C_1210_3225Metric"


def r(ref, val, sheet, xy, a, b, fp=RFP, **kw):
    return part(ref, val, sheet, xy, fp, {1:a, 2:b}, kind="r", **kw)


def c(ref, val, sheet, xy, a, b="GND", fp=CFP, **kw):
    return part(ref, val, sheet, xy, fp, {1:a, 2:b}, kind="c", **kw)


# Connector contacts remain one-to-one even if local electronics are unpowered.
# Root design review must replace RAW_BUS_N with verified connector pin roles.
BUS_PIN_NETS = {i: f"RAW_BUS_{i}" for i in range(1, 7)}
BUS_FP = "Connector_Molex:Molex_Micro-Fit_3.0_43045-0600_2x03_P3.00mm_Horizontal"
for ref, xy in [("J1", (65, 65)), ("J2", (165, 65))]:
    part(ref, "43045-0600 / BUS", "bus-tag-reader", xy, BUS_FP, BUS_PIN_NETS,
         names={i:f"CONTACT_{i}" for i in range(1,7)},right=range(1,7) if ref=="J1" else ())

part("U4", "THVD1450DR / RX only", "bus-tag-reader", (95, 130),
     "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
     {1:"BUS_RO",2:"GND",3:"GND",4:"GND",5:"GND",6:"BUS_A",7:"BUS_B",8:"3V3"},
     names={1:"R",2:"~{RE}",3:"DE",4:"D",5:"GND",6:"A",7:"B",8:"VCC"},
     types={1:"output",2:"input",3:"input",4:"input",5:"power_in",6:"bidirectional",7:"bidirectional",8:"power_in"},
     right=(1,), datasheet="https://www.ti.com/lit/ds/symlink/thvd1450.pdf", vmax="5.5", imax="UNCONFIRMED",
     note="Receiver enabled and driver disabled by copper. No MCU transmit or DE connection.")
r("R20", "33R", "bus-tag-reader", (160, 125), "BUS_RO", "BUS_RX")
c("C20", "100nF 16V X7R", "bus-tag-reader", (160, 145), "3V3")
# Provisional pad-number interpretation is isolated by four unpopulated links.
# Populate only after polarity/continuity qualification on the intended cable.
r("R40", "0R QUALIFICATION / DNP", "bus-tag-reader", (260,95), "RAW_BUS_3", "BUS_24V",fp="Resistor_SMD:R_1206_3216Metric",dnp=True)
r("R41", "0R QUALIFICATION / DNP", "bus-tag-reader", (360,95), "RAW_BUS_2", "GND",fp="Resistor_SMD:R_1206_3216Metric",dnp=True)
r("R42", "10R QUALIFICATION / DNP", "bus-tag-reader", (260,145), "RAW_BUS_6", "BUS_A",fp="Resistor_SMD:R_1206_3216Metric",dnp=True)
r("R43", "10R QUALIFICATION / DNP", "bus-tag-reader", (360,145), "RAW_BUS_1", "BUS_B",fp="Resistor_SMD:R_1206_3216Metric",dnp=True)

# Protected local power branch. No fuse, diode or switch is in the pass-through.
part("F1", "SF-2410FP050T-2 / 0.5A", "power", (55, 45),
     "bus-tag-reader:Fuse_2410_6125", {1:"BUS_24V",2:"24V_FUSED"}, kind="r",
     datasheet="https://www.bourns.com/docs/product-datasheets/sf-2410fp-t.pdf")
part("D1", "PMEG10010ELRX", "power", (135,45), "Diode_SMD:Nexperia_CFP3_SOD-123W",
     {1:"24V_CLAMPED",2:"24V_FUSED"},kind="d",names={1:"K",2:"A"},
     datasheet="https://assets.nexperia.com/documents/data-sheet/PMEG10010ELR.pdf",vmax="100",imax="1")
part("D2", "SMBJ33A-13-F", "power", (215,45), "Diode_SMD:D_SMB",
     {1:"24V_CLAMPED",2:"GND"},kind="d",names={1:"K",2:"A"},
     datasheet="https://www.diodes.com/assets/Datasheets/ds19003.pdf",vmax="33",imax="UNCONFIRMED")
r("R1", "0R / 10A jumper", "power", (305,45), "24V_CLAMPED", "VIN_BUCK", fp="Resistor_SMD:R_1206_3216Metric")

part("U2", "LMR36510ADDAR", "power", (100,105),
     "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm_ThermalVias",
     {1:"GND",2:"VIN_BUCK",3:"EN_5V",4:None,5:"FB_5V",6:"VCC_5V",7:"BOOT_5V",8:"SW_5V",9:"GND"},
     names={1:"PGND",2:"VIN",3:"EN",4:"PG",5:"FB",6:"VCC",7:"BOOT",8:"SW",9:"EP"},
     types={1:"power_in",2:"power_in",3:"input",4:"open_collector",5:"input",6:"power_out",7:"input",8:"output",9:"passive"},
     right=(4,5,7,8), datasheet="https://www.ti.com/lit/ds/symlink/lmr36510.pdf",vmax="65",imax="1")
part("L1", "22uH SRN1060-220M", "power", (210,90), "Inductor_SMD:L_Bourns-SRN1060",
     {1:"SW_5V",2:"5V_LOCAL"},kind="l")
r("R2", "100k 1%", "power", (210,110), "5V_LOCAL", "FB_5V")
r("R3", "24.9k 1%", "power", (305,110), "FB_5V", "GND")
r("R4", "140k 1%", "power", (65,165), "VIN_BUCK", "EN_5V")
r("R5", "10k 1%", "power", (165,165), "EN_5V", "GND")
c("C1", "2.2uF 100V X7R", "power", (50,210), "VIN_BUCK",fp=CFP1210)
c("C2", "2.2uF 100V X7R", "power", (145,210), "VIN_BUCK",fp=CFP1210)
c("C3", "220nF 100V X7R", "power", (240,210), "VIN_BUCK",fp="Capacitor_SMD:C_0805_2012Metric")
c("C4", "1uF 16V X7R", "power", (335,210), "VCC_5V")
c("C5", "100nF 50V X7R", "power", (305,165), "BOOT_5V", "SW_5V")
c("C6", "22uF 25V X7R", "power", (240,240), "5V_LOCAL",fp=CFP1210)
c("C7", "22uF 25V X7R", "power", (335,240), "5V_LOCAL",fp=CFP1210)

part("U3", "AP63203WU-7", "logic-power", (90,70), "Package_TO_SOT_SMD:TSOT-23-6",
     {1:"3V3",2:"5V_LOCAL",3:"5V_LOCAL",4:"GND",5:"SW_3V3",6:"BOOT_3V3"},
     names={1:"FB",2:"EN",3:"VIN",4:"GND",5:"SW",6:"BST"},
     types={1:"input",2:"input",3:"power_in",4:"power_in",5:"output",6:"input"},right=(1,5,6),
     datasheet="https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf",vmax="32",imax="2")
part("L2", "4.7uH SRN6045-4R7Y", "logic-power", (205,65), "bus-tag-reader:L_Bourns_SRN6045_6x6",
     {1:"SW_3V3",2:"3V3"},kind="l")
c("C8", "10uF 16V X7R", "logic-power", (65,130), "5V_LOCAL",fp="Capacitor_SMD:C_1206_3216Metric")
c("C9", "100nF 50V X7R", "logic-power", (165,130), "5V_LOCAL")
c("C10", "100nF 50V X7R", "logic-power", (305,65), "BOOT_3V3", "SW_3V3")
c("C11", "22uF 25V X7R", "logic-power", (265,130), "3V3",fp=CFP1210)
c("C12", "22uF 25V X7R", "logic-power", (365,130), "3V3",fp=CFP1210)

# Module pin numbering: Espressif ESP32-C3-MINI-1 datasheet v2.2 Table 3-1.
grounds=[1,2,11,14,*range(36,54)]
nc=[4,7,9,10,15,17,24,25,28,29,32,33,34,35]
mcupins={i:"GND" for i in grounds}
mcupins.update({i:None for i in nc})
mcupins.update({3:"3V3",5:"STRAP_IO2",6:"ENC_CLK",8:"CHIP_EN",12:"BUZZER",13:"ENC_SW",16:None,
               18:"ENC_DT",19:"SDA",20:"SCL",21:None,22:"STRAP_IO8",23:"BOOT_IO9",
               26:"USB_DM_MCU",27:"USB_DP_MCU",30:"BUS_RX",31:None})
mcunames={i:"GND" for i in grounds}
mcunames.update({i:"NC" for i in nc})
mcunames.update({3:"3V3",5:"IO2 / strap",6:"GPIO3",8:"EN",12:"GPIO0",13:"GPIO1",16:"IO10",
                18:"GPIO4",19:"GPIO5",20:"GPIO6",21:"IO7",22:"IO8 / strap",23:"IO9 / BOOT",
                26:"IO18 / USB D-",27:"IO19 / USB D+",30:"GPIO20",31:"IO21 / U0TXD"})
types={i:"power_in" for i in grounds};types.update({i:"no_connect" for i in nc});types.update({3:"power_in",8:"input"})
for i in mcupins:
    types.setdefault(i,"bidirectional")
part("U1", "ESP32-C3-MINI-1-N4X", "controller", (115,105),
     "bus-tag-reader:ESP32-C3-MINI-1_EdgeMount", mcupins,names=mcunames,types=types,
     right=(6,12,13,18,19,20,26,27,30,31,16,21),
     datasheet="https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf",vmax="3.6",imax="UNCONFIRMED",kind="mcu")
r("R21", "10k", "controller", (65,200), "3V3", "CHIP_EN")
c("C21", "1uF 16V X7R", "controller", (165,200), "CHIP_EN")
part("SW1", "RESET", "controller", (265,200),"Button_Switch_SMD:SW_SPST_TL3342", {1:"CHIP_EN",2:"GND"},kind="switch")
r("R22", "10k", "controller", (65,240), "3V3", "BOOT_IO9")
part("SW2", "BOOT", "controller", (165,240),"Button_Switch_SMD:SW_SPST_TL3342", {1:"BOOT_IO9",2:"GND"},kind="switch")
r("R23", "10k", "controller", (265,240), "3V3", "STRAP_IO8")
r("R24", "10k", "controller", (365,240), "3V3", "STRAP_IO2")
c("C22", "10uF 16V X7R", "controller", (245,65), "3V3",fp="Capacitor_SMD:C_0805_2012Metric")
c("C23", "100nF 16V X7R", "controller", (345,65), "3V3")

# Existing plug harness orders intentionally preserved on the new device.
for ref,val,xy,pins in [
    ("J3","PN532 I2C",(65,50),{1:"GND",2:"3V3",3:"SDA",4:"SCL"}),
    ("J4","OLED I2C",(165,50),{1:"GND",2:"3V3",3:"SCL",4:"SDA"}),
    ("J5","EC11 ENCODER",(265,50),{1:"ENC_CLK",2:"GND",3:"ENC_DT",4:"ENC_SW",5:"3V3"}),
    ("J6","BUZZER",(365,50),{1:"5V_LOCAL",2:"BZ_MINUS"})]:
    qty=len(pins)
    part(ref,val,"user-interface",xy,f"Connector_JST:JST_XH_B{qty}B-XH-A_1x0{qty}_P2.50mm_Vertical",pins,
         names={p:net for p,net in pins.items()})
r("R25", "220R", "user-interface", (65,125), "BUZZER", "BZ_GATE")
r("R26", "100k", "user-interface", (65,165), "BZ_GATE", "GND")
part("Q1","AO3400A","user-interface",(165,130),"Package_TO_SOT_SMD:SOT-23",
     {1:"BZ_GATE",2:"GND",3:"BZ_MINUS"},names={1:"G",2:"S",3:"D"},types={1:"input",2:"passive",3:"passive"},right=(3,),
     datasheet="https://aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf",vmax="30",imax="5.7")
part("D3","M7","user-interface",(265,125),"Diode_SMD:D_SMA",{1:"5V_LOCAL",2:"BZ_MINUS"},kind="d",names={1:"K",2:"A"},
     datasheet="https://diotec.com/en/product/M7.html",vmax="1000",imax="1")
r("R27", "4.7k / DNP if modules fitted", "user-interface", (265,165), "3V3", "SDA",dnp=True)
r("R28", "4.7k / DNP if modules fitted", "user-interface", (365,165), "3V3", "SCL",dnp=True)
c("C24", "10uF 16V X7R", "user-interface", (65,225), "3V3",fp="Capacitor_SMD:C_0805_2012Metric")
c("C25", "100nF 16V X7R", "user-interface", (165,225), "3V3")

# USB service sheet is populated by explicit reviewed host-VBUS-controlled switch.
# The USB cable never powers 5V_LOCAL or 3V3.
usb_pins={"A1":"GND","A4":"USB_VBUS","A5":"USB_CC1","A6":"USB_DP_HOST","A7":"USB_DM_HOST","A8":None,"A9":"USB_VBUS","A12":"GND",
          "B1":"GND","B4":"USB_VBUS","B5":"USB_CC2","B6":"USB_DP_HOST","B7":"USB_DM_HOST","B8":None,"B9":"USB_VBUS","B12":"GND","SH":"GND"}
part("J7","GCT USB4105-GF-A","usb-service",(60,75),
     "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",usb_pins,
     names={k:v or "SBU / NC" for k,v in usb_pins.items()})
part("U5","TS3USB221DRCR","usb-service",(180,75),"Package_SON:Texas_DRC0010J",
     {1:"USB_DP_SWITCH",2:"USB_DM_SWITCH",3:None,4:None,5:"GND",6:"USB_OE_N",7:"USB_DM_HOST",8:"USB_DP_HOST",9:"GND",10:"3V3",11:"GND"},
     names={1:"1D+",2:"1D-",3:"2D+",4:"2D-",5:"GND",6:"~{OE}",7:"D-",8:"D+",9:"S",10:"VCC",11:"EP"},
     types={1:"bidirectional",2:"bidirectional",3:"bidirectional",4:"bidirectional",5:"power_in",6:"input",7:"bidirectional",8:"bidirectional",9:"input",10:"power_in",11:"passive"},
     right=(1,2),datasheet="https://www.ti.com/lit/ds/symlink/ts3usb221.pdf",vmax="3.6",imax="UNCONFIRMED",
     note="EP11 is soldered to GND copper; GND pin5 remains separately connected.")
r("R30","22R","usb-service",(305,55),"USB_DP_SWITCH","USB_DP_MCU")
r("R31","22R","usb-service",(305,90),"USB_DM_SWITCH","USB_DM_MCU")
c("C26","100nF 16V X7R","usb-service",(305,125),"3V3")
r("R32","10k","usb-service",(60,155),"3V3","USB_OE_N")
part("Q2","BSS138LT1G","usb-service",(180,160),"Package_TO_SOT_SMD:SOT-23",
     {1:"USB_VBUS_GATE",2:"GND",3:"USB_OE_N"},names={1:"G",2:"S",3:"D"},types={1:"input",2:"passive",3:"passive"},right=(3,),
     datasheet="https://www.onsemi.com/download/data-sheet/pdf/bss138lt1-d.pdf",vmax="50",imax="UNCONFIRMED")
r("R33","10k","usb-service",(60,195),"USB_VBUS","USB_VBUS_GATE")
r("R34","100k","usb-service",(180,220),"USB_VBUS_GATE","GND")
r("R35","5.1k 1%","usb-service",(305,170),"USB_CC1","GND")
r("R36","5.1k 1%","usb-service",(305,205),"USB_CC2","GND")
part("D4","TPD2EUSB30ADRTR","usb-service",(365,130),"Package_TO_SOT_SMD:Texas_DRT-3",
     {1:"USB_DP_HOST",2:"USB_DM_HOST",3:"GND"},names={1:"D+",2:"D-",3:"GND"},
     types={1:"passive",2:"passive",3:"passive"},
     datasheet="https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf",vmax="3.6",imax="UNCONFIRMED",
     note="Rail-less USB ESD array at the connector side, before U5.")

# Reviewed power BOM is maintained with its design note by the power designer.
# Electrical pin assignment remains explicit above; procurement metadata comes
# from that reviewed table to prevent stale package and manufacturer details.
power_bom=OUT.parent/"power-bom.csv"
if power_bom.exists():
    by_ref={p["ref"]:p for p in PARTS}
    for row in csv.DictReader(power_bom.open(newline="",encoding="utf-8")):
        p=by_ref[row["ref"]]
        p.update(mpn=row["mpn"],manufacturer=row["manufacturer"],lcsc=row["lcsc"],datasheet=row["datasheet"],
                 rating_note=row["vmax_basis"]+"; "+row["imax_basis"])
        if row["kind"]=="active":
            p.update(vmax=row["vmax"],imax=row["imax"])
for p in PARTS:
    if p['ref'] in ('R1','R40','R41'):
        p.update(mpn='CRCW12060000Z0EAHP',manufacturer='Vishay',datasheet='https://www.vishay.com/docs/20043/crcwhpe3.pdf',
                 rating_note='10 A series jumper rating; R40/R41 remain DNP pending physical bus qualification.')


from bus_tag_reader_drawing import TITLES, render
SHEETS = {name: (title, []) for name, title in TITLES.items()}

# Explicit power-origin declarations after passive fuse/diode/inductor networks.
# These affect ERC only; they are not physical parts and never enter the PCB BOM.
FLAGS=[]
for idx,(net,sheet,xy) in enumerate([
    ("GND","logic-power",(65,240)),("3V3","logic-power",(165,240)),
    ("5V_LOCAL","logic-power",(265,240)),("VIN_BUCK","power",(65,260))],1):
    p=dict(ref=f"#FLG{idx:02d}",value="PWR_FLAG",sheet=sheet,xy=[round(v/1.27)*1.27 for v in xy],
           footprint="",pins={"1":net},kind="flag",names={"1":"pwr"},types={"1":"power_out"},
           right=[],datasheet="",vmax="",imax="",note="",dnp=False,uuid=uid("powerflag:"+net))
    FLAGS.append(p)


# Presentation is separate from the electrical table and PCB manifest.
symbol_def, ground_def, sheet_text = render(globals())


def two_pad_footprint(name,source,body,pad_size,pad_x,courtyard,silk_y):
    """Symmetric SMD footprint from the manufacturer's dimensioned land pattern."""
    w,h=body;cw,ch=courtyard
    s=[f'(footprint {q(name)}(version 20260206)(generator "pcbnew")(layer "F.Cu")(descr {q(source)})(attr smd)',
       f'(property "Reference" "REF**"(at 0 {n(-ch-1.5)} 0)(layer "F.SilkS"){effects(1)})',
       f'(property "Value" {q(name)}(at 0 {n(ch+1.5)} 0)(layer "F.Fab"){effects(1)})',
       f'(fp_rect(start {n(-w/2)} {n(-h/2)})(end {n(w/2)} {n(h/2)})(stroke(width 0.1)(type solid))(fill none)(layer "F.Fab"))',
       f'(fp_rect(start {n(-cw)} {n(-ch)})(end {n(cw)} {n(ch)})(stroke(width 0.05)(type solid))(fill none)(layer "F.CrtYd"))']
    for yy in (-silk_y,silk_y):
        s += [f'(fp_line(start {n(-w/2)} {n(yy)})(end {n(w/2)} {n(yy)})(stroke(width 0.12)(type solid))(layer "F.SilkS"))']
    for num,x in ((1,-pad_x),(2,pad_x)):
        s += [f'(pad {q(num)} smd rect(at {n(x)} 0)(size {n(pad_size[0])} {n(pad_size[1])})(layers "F.Cu" "F.Paste" "F.Mask"))']
    s += [')']
    return '\n'.join(s)+'\n'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    fp=OUT/'bus-tag-reader.pretty';fp.mkdir(exist_ok=True)
    # Bourns SF-2410FP-T drawing p4: pads1.96x2.95mm, gap3.15mm.
    (fp/'Fuse_2410_6125.kicad_mod').write_text(two_pad_footprint('Fuse_2410_6125',
        'Bourns SF-2410FP-T recommended pad layout, p4: https://www.bourns.com/docs/product-datasheets/sf-2410fp-t.pdf',
        (6.1,2.6),(1.96,2.95),2.555,(3.8,2.0),1.8))
    # Bourns SRN6045 drawing p1: overallland6.0x2.5mm with2.0mmgap.
    (fp/'L_Bourns_SRN6045_6x6.kicad_mod').write_text(two_pad_footprint('L_Bourns_SRN6045_6x6',
        'Bourns SRN6045 recommended layout, p1: https://www.bourns.com/docs/product-datasheets/srn6045.pdf',
        (6.0,6.0),(2.0,2.5),2.0,(3.35,3.35),3.2))
    # Preserve an existing project configuration (and any later PCB settings).
    pro=OUT/(PROJECT+".kicad_pro")
    if not pro.exists():
        pro.write_text(json.dumps({"meta":{"filename":pro.name,"version":1}},indent=2)+"\n")
    (OUT/"sym-lib-table").write_text('(sym_lib_table (version 7)(lib (name "bus_tag_reader")(type "KiCad")(uri "${KIPRJMOD}/bus_tag_reader.kicad_sym")(options "")(descr "Bus Tag Reader prototype symbols")))\n')
    libs=['(lib (name "bus-tag-reader")(type "KiCad")(uri "${KIPRJMOD}/bus-tag-reader.pretty")(options "")(descr "Bus Tag Reader device-specific footprints"))']
    for name in sorted({p['footprint'].split(':')[0] for p in PARTS if ':' in p['footprint']} - {'bus-tag-reader'}):
        libs.append(f'(lib (name {q(name)})(type "KiCad")(uri "${{KICAD10_FOOTPRINT_DIR}}/{name}.pretty")(options "")(descr "KiCad stock footprints"))')
    (OUT/"fp-lib-table").write_text('(fp_lib_table (version 7)'+''.join(libs)+')\n')
    (OUT/"bus_tag_reader.kicad_sym").write_text('(kicad_symbol_lib (version 20241209)(generator "kicad_symbol_editor")\n'+"\n".join(symbol_def(p) for p in PARTS+FLAGS)+"\n"+ground_def()+')\n')
    for name in SHEETS:(OUT/(name+".kicad_sch")).write_text(sheet_text(name))
    manifest={"device":"bus-tag-reader","revision":"A-prototype","root_uuid":ROOT_ID,
              "connector_pin_map_status":"UNVALIDATED", "bus_pin_nets":BUS_PIN_NETS,
              "source":"tools/generate_bus_tag_reader.py","components":PARTS}
    (OUT/"components.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")
    print(f"Generated {len(SHEETS)} sheets and {len(PARTS)} components in {OUT}")


if __name__=="__main__":
    main()
