#!/usr/bin/env python3
"""Generate the actual Rev B 89 x 52 mm PCB from the exported schematic.

Run with KiCad's Python: /usr/bin/python3 tools/generate_bus_tag_reader_revb_pcb.py
The default imports the reviewed routing session. --unrouted deliberately makes
an autorouter input. Socket height, USB face and physical interlock remain
unqualified; placement assumptions are written separately from measurements.
"""
from __future__ import annotations
import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
import pcbnew as pcb
from bus_tag_reader_revb_power_routes import POWER_PLACEMENT, add_power_routes
from bus_tag_reader_revb_routing import constrained_dsn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'devices/bus-tag-reader/kicad-rev-b'
PROJECT = 'bus-tag-reader-rev-b'
BOARD = OUT / (PROJECT+'.kicad_pcb')
STOCK = Path('/usr/share/kicad/footprints')
NS = uuid.UUID('5f1704a9-f6e2-41e2-85cc-9305d8be9c40')
PLACEMENT = {
    **POWER_PLACEMENT,
    'J1': (17,8.92,0), 'J2': (66,8.92,0),
    'U1': (36.88,2.37,0),
    'R40': (28,14.7,270), 'R41': (14,15,270),
    'R42': (65,17,0), 'R43': (61,15,270),
    'U4': (59,20,180), 'R20': (63.5,24.1,0), 'C20': (59,24.3,0),
    'U6': (58,4,0), 'C30': (55.4,4,270), 'C31': (60.6,4,270),
    'C22': (57.2,8,0), 'C23': (57.2,10,0),
    'U7': (31,6.8,0), 'C32': (31,2.3,0), 'C33': (33.5,2.3,90),
    'R50': (33.5,14,90), 'R51': (31,14,90),
    'Q2': (6.5,16,0), 'R32': (4,19,0),
    'R33': (4,21.3,0), 'R34': (10.7,16,90),
    'J3': (67,47,0), 'J4': (48,47,0), 'J5': (30,47.7,0),
    'J6': (80.5,35.5,90), 'Q1': (82,16.3,0), 'D3': (83,20,180),
    'R25': (79,16,90), 'R26': (85,16.3,90),
    'R27': (60.5,45,0), 'R28': (60.5,47,0),
    'C24': (60.5,42.4,0), 'C25': (64.2,42.4,0),
}


def point(x,y): return pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y))
def stable(value): return pcb.KIID(str(uuid.uuid5(NS,'pcb:'+value)))


def schematic_data(manifest):
    with tempfile.TemporaryDirectory(prefix='bus-revb-netlist-') as temp:
        xml=Path(temp)/'netlist.xml'
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','--output',str(xml),str(OUT/(PROJECT+'.kicad_sch'))],check=True)
        root=ET.parse(xml).getroot()
    parts={}
    for e in root.findall('./components/comp'):
        parts[e.get('ref')]={'value':e.findtext('value'),'footprint':e.findtext('footprint'),
            'dnp':any(p.get('name')=='dnp' for p in e.findall('property')),
            'fields':{p.get('name'):p.text or '' for p in e.findall('./fields/field')}}
    pins={};nets={}
    for net in root.findall('./nets/net'):
        name=net.get('name','').removeprefix('/')
        nodes={(p.get('ref'),p.get('pin')) for p in net.findall('node')}
        nets[name]=nodes
        for pair in nodes:
            if pair in pins: raise ValueError(f'duplicate pin {pair}')
            pins[pair]=name
    expected={p['ref']:p for p in manifest['components']}
    if set(parts)!=set(expected): raise ValueError('schematic/manifest component set differs')
    for ref,c in expected.items():
        for key in ['value','footprint','dnp']:
            if parts[ref][key]!=c[key]: raise ValueError(f'{ref}: {key} mismatch')
        for pin,net in c['pins'].items():
            actual=pins.get((ref,pin))
            if net is None:
                if not actual or not actual.startswith('unconnected-') or nets[actual]!={(ref,pin)}:
                    raise ValueError(f'{ref}.{pin}: no-connect mismatch')
            elif actual!=net: raise ValueError(f'{ref}.{pin}: {actual} != {net}')
    return {'components':parts,'pins':pins,'nets':nets}


def setup_project():
    path=OUT/(PROJECT+'.kicad_pro');d=json.loads(path.read_text())
    base=json.loads((OUT/'board-rules.json').read_text())
    settings=base['net_settings']
    for c in settings['classes']:
        if c['name']=='Default': c['track_width']=0.2
    patterns=settings['netclass_patterns']
    for pattern in patterns:
        if pattern['pattern']=='5V_LOCAL':pattern['pattern']='BUS_5V'
    for net in ['C3_5V','3V3_MCU','3V3_PERIPH']:
        patterns.append({'netclass':'LocalPower','pattern':net})
    d['net_settings']=settings
    d['board']=base['board']
    d['board']['design_settings']['rules']['min_copper_edge_clearance']=0.5
    d['board']['design_settings']['rules']['min_silk_clearance']=0.1
    path.write_text(json.dumps(d,indent=2)+'\n')


def prepare_edge_silkscreens():
    """Crop only ink outside the edge; preserve all pads/courtyards/body geometry.

    The socket and right-angle headers intentionally meet the front edge. Keep
    project-local footprint copies so the library comparison sees the actual
    edited ink, rather than waiving a library-mismatch warning.
    """
    targets=[('Connector_Molex','Molex_Micro-Fit_3.0_43045-0600_2x03_P3.00mm_Horizontal',8.92),
             ('spoolwarden','ESP32-C3_SuperMini_Socket',2.37)]
    for lib,name,origin_y in targets:
        local=OUT/(lib+'.pretty');local.mkdir(exist_ok=True)
        source=local if (local/(name+'.kicad_mod')).exists() else STOCK/(lib+'.pretty')
        # Editing only complete top-level ink expressions avoids rewriting
        # library geometry or invoking KiCad's ownership-sensitive writer.
        raw=(source/(name+'.kicad_mod')).read_text()
        spans=[];depth=0;quoted=False;escaped=False;start=None
        for i,ch in enumerate(raw):
            if quoted:
                if escaped:escaped=False
                elif ch=='\\':escaped=True
                elif ch=='"':quoted=False
            elif ch=='"':quoted=True
            elif ch=='(':
                depth+=1
                if depth==2:start=i
            elif ch==')':
                if depth==2:spans.append((start,i+1))
                depth-=1
        for start,end in reversed(spans):
            block=raw[start:end]
            if not re.match(r'\(fp_(?:line|rect|text)\b',block) or '(layer "F.SilkS")' not in block:continue
            points=re.findall(r'\((?:start|end|at)\s+[-\d.]+\s+([-\d.]+)',block)
            if points and min(map(float,points))-0.1 < 0.15-origin_y:
                raw=raw[:start]+raw[end:]
        (local/(name+'.kicad_mod')).write_text(raw)
    table=OUT/'fp-lib-table';s=table.read_text()
    s=s.replace('${KICAD10_FOOTPRINT_DIR}/Connector_Molex.pretty','${KIPRJMOD}/Connector_Molex.pretty')
    table.write_text(s)


def save_board(board):
    pcb.SaveBoard(str(BOARD),board)
    s=BOARD.read_text()
    if '(stackup' not in s:
        stack='''\t\t(stackup
            (layer "F.SilkS" (type "Top Silk Screen"))
            (layer "F.Paste" (type "Top Solder Paste"))
            (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
            (layer "F.Cu" (type "copper") (thickness 0.07))
            (layer "dielectric 1" (type "core") (thickness 1.44) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
            (layer "B.Cu" (type "copper") (thickness 0.07))
            (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
            (layer "B.Paste" (type "Bottom Solder Paste"))
            (layer "B.SilkS" (type "Bottom Silk Screen"))
            (copper_finish "ENIG") (dielectric_constraints no)
            (edge_connector no) (castellated_pads no) (edge_plating no)
        )
'''
        s=s.replace('\t(setup\n','\t(setup\n'+stack,1)
        BOARD.write_text(s)


def text(board,value,x,y,size=0.9,layer=pcb.F_SilkS):
    t=pcb.PCB_TEXT(board);t.SetText(value);t.SetPosition(point(x,y))
    t.SetTextSize(point(size,size));t.SetTextThickness(pcb.FromMM(0.13));t.SetLayer(layer)
    t.SetUuid(stable('text:'+value));t.SetMirrored(layer==pcb.B_SilkS);board.Add(t)


def mounting(board):
    data=json.loads((OUT.parent/'rev-b-packet/mechanical.json').read_text())
    for i,h in enumerate(data['board']['mounting_holes'],1):
        size='3.2mm_M3' if h['type']=='M3' else '2.2mm_M2'
        f=pcb.FootprintLoad(str(STOCK/'MountingHole.pretty'),'MountingHole_'+size)
        f.SetReference(h['id']);f.SetPosition(point(h['x'],h['y']))
        f.SetAttributes(pcb.FP_BOARD_ONLY|pcb.FP_EXCLUDE_FROM_BOM|pcb.FP_EXCLUDE_FROM_POS_FILES)
        f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetUuid(stable('mount:'+h['id']));board.Add(f)
        for layer in [pcb.F_Cu,pcb.B_Cu]:
            z=pcb.ZONE(board);z.SetIsRuleArea(True);z.SetLayer(layer);z.SetZoneName(h['id']+' copper exclusion')
            z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowZoneFills(True)
            z.SetDoNotAllowFootprints(False);z.SetUuid(stable('mount-rule:'+h['id']+':'+str(layer)))
            # Circumscribe the nominal circle so polygon chords never admit
            # copper inside the required radius (maximum excess < 0.004 mm).
            poly=z.Outline();poly.NewOutline();radius=h['copper_keepout_radius']/math.cos(math.pi/72)
            for k in range(72):
                a=k*2*math.pi/72
                poly.Append(pcb.FromMM(h['x']+radius*math.cos(a)),pcb.FromMM(h['y']+radius*math.sin(a)))
            # NPTHs contain no copper, but KiCad's pad restriction also tests
            # their mechanical pad objects. An inner cutout admits only the
            # existing drill; normal hole clearance still excludes all copper.
            poly.NewHole()
            inner=(h['drill']/2)/math.cos(math.pi/72)+0.01
            for k in range(72):
                a=-k*2*math.pi/72
                poly.Append(pcb.FromMM(h['x']+inner*math.cos(a)),pcb.FromMM(h['y']+inner*math.sin(a)),0,0)
            board.Add(z)
    corners=[(0,0),(89,0),(89,52),(0,52)]
    for i,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
        edge=pcb.PCB_SHAPE(board);edge.SetShape(pcb.SHAPE_T_SEGMENT);edge.SetStart(point(*a));edge.SetEnd(point(*b))
        edge.SetLayer(pcb.Edge_Cuts);edge.SetWidth(pcb.FromMM(0.05));edge.SetUuid(stable('edge:'+str(i)));board.Add(edge)


def plane(board,layer):
    z=pcb.ZONE(board);z.SetNet(board.FindNet('GND'));z.SetLayer(layer)
    z.SetLocalClearance(pcb.FromMM(0.25));z.SetThermalReliefGap(pcb.FromMM(0.25));z.SetThermalReliefSpokeWidth(pcb.FromMM(0.3))
    z.SetPadConnection(pcb.ZONE_CONNECTION_FULL);z.SetMinThickness(pcb.FromMM(0.25));z.SetUuid(stable('ground:'+str(layer)))
    p=z.Outline();p.NewOutline()
    for x,y in [(0.5,0.5),(88.5,0.5),(88.5,51.5),(0.5,51.5)]:p.Append(pcb.FromMM(x),pcb.FromMM(y))
    board.Add(z)


def bus_routes(board):
    def route(net,layer,width,pts):
        for n,(a,b) in enumerate(zip(pts,pts[1:])):
            t=pcb.PCB_TRACK(board);t.SetStart(point(*a));t.SetEnd(point(*b));t.SetWidth(pcb.FromMM(width))
            t.SetLayer(layer);t.SetNet(board.FindNet(net));t.SetLocked(True);t.SetUuid(stable(f'trunk:{net}:{width}:{n}'));board.Add(t)
    route('RAW_BUS_3',pcb.B_Cu,1.5,[(23,8.92),(28,8.92),(31,11.92),(31,25.4),(33,27.4),(72.2,27.4),(74.2,25.4),(74.2,8.92),(72,8.92)])
    route('RAW_BUS_2',pcb.B_Cu,1.5,[(20,8.92),(20,7.17),(12.5,7.17),(12.5,26.9),(15,29.4),(74,29.4),(76.5,26.9),(76.5,7.17),(69,7.17),(69,8.92)])
    route('RAW_BUS_3',pcb.F_Cu,0.5,[(23,8.92),(26.5,8.92),(28,10.42),(28,13.2375)])
    route('RAW_BUS_2',pcb.F_Cu,0.5,[(20,8.92),(18.7,10.22),(14,10.22),(14,13.5375)])


def finish_routing(board):
    """Reviewed, explicit corrections to the included routing session.

    The U3 load must join the output bank, not its narrow sense branch. A
    short two-via ground bridge joins U7's front-layer island to the main
    ground plane. Fail if the expected session geometry has changed.
    """
    def xy(q):return round(pcb.ToMM(q.x),4),round(pcb.ToMM(q.y),4)
    old={ (65.0986,30.1736),(63.0852,32.187) }
    matches=[t for t in board.GetTracks() if not isinstance(t,pcb.PCB_VIA)
             and t.GetLayer()==pcb.F_Cu and t.GetNetname()=='3V3_PERIPH'
             and {xy(t.GetStart()),xy(t.GetEnd())}==old]
    if len(matches)!=1:raise ValueError('Reviewed U3 load attachment changed; review the new routing session')
    board.Remove(matches[0])
    def route(net,layer,width,pts,label):
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            t=pcb.PCB_TRACK(board);t.SetStart(point(*a));t.SetEnd(point(*b));t.SetWidth(pcb.FromMM(width))
            t.SetLayer(layer);t.SetNet(board.FindNet(net));t.SetLocked(True);t.SetUuid(stable(label+':'+str(i)));board.Add(t)
    route('3V3_PERIPH',pcb.F_Cu,0.5,[(63.0852,32.187),(63.8982,33),(65.825,33)],'peripheral-load-bank')
    for i,(x,y) in enumerate([(26.9,6.3),(26.9,5.0)]):
        v=pcb.PCB_VIA(board);v.SetPosition(point(x,y));v.SetWidth(pcb.FromMM(0.6));v.SetDrill(pcb.FromMM(0.3))
        v.SetViaType(pcb.VIATYPE_THROUGH);v.SetLayerPair(pcb.F_Cu,pcb.B_Cu);v.SetNet(board.FindNet('GND'))
        v.SetLocked(True);v.SetUuid(stable('U7-ground-via:'+str(i)));board.Add(v)
    route('GND',pcb.B_Cu,0.4,[(26.9,6.3),(26.9,5.0)],'U7-ground-bridge')


def assumptions():
    return {'revision':'B prototype CAD','units':'mm','physical_qualification_complete':False,
        'board_outline':[89,52],'finished_thickness_target':1.6,'copper_layers':2,'outer_copper_oz':2,
        'U1_socket_origin':[36.88,2.37],'U1_rotation_degrees':0,'nominal_U1_body_front_y':0,
        'native_USB_mating_face_y_measured':None,'native_USB_mating_axis_z_measured':None,
        'module_stack_height_measured':None,'J1_pad1_origin':[17,8.92],'J2_pad1_origin':[66,8.92],
        'bus_header_rotation_degrees':0,'bus_header_front_y_candidate':0,'bus_header_axes_x':[20,69],
        'usb_axis_x_candidate':44.5,'header_stock_fab_width':13.15,'header_primary_nominal_width':12.65,
        'manufacturer_footprint_difference_reconciled':False,'antenna_keepout_preserved':True,
        'through_power_trace_width':1.5,'through_return_trace_width':1.5,
        'through_power_layer':'B.Cu','through_return_layer':'B.Cu',
        'mounting_exclusion_polygon':'72-sided circumscribed annulus; inner cutout inside NPTH clearance',
        'through_current_5A_qualified':False}


def build(session=None):
    setup_project();prepare_edge_silkscreens();manifest=json.loads((OUT/'components.json').read_text());design=schematic_data(manifest)
    if set(PLACEMENT)!={p['ref'] for p in manifest['components']}:raise ValueError('placement set mismatch')
    b=pcb.BOARD();b.SetFileName(str(BOARD));b.SetCopperLayerCount(2)
    b.GetDesignSettings().SetBoardThickness(pcb.FromMM(1.6))
    title=pcb.TITLE_BLOCK();title.SetTitle('Spoolwarden Bus Tag Reader / socketed C3');title.SetRevision('B - engineering prototype')
    title.SetDate('2026-12-08');title.SetComment(0,'89 x 52 mm standard carrier; two layers; protected bus branch; RX only')
    title.SetComment(1,'MECHANICAL INTERLOCK REQUIRED - CABLE/MODULE FIT NOT QUALIFIED');b.SetTitleBlock(title)
    for net in sorted(design['nets']):b.Add(pcb.NETINFO_ITEM(b,net))
    for c in manifest['components']:
        ref=c['ref'];lib,name=c['footprint'].split(':',1)
        local=OUT/(lib+'.pretty');path=local if local.exists() else STOCK/(lib+'.pretty')
        f=pcb.FootprintLoad(str(path),name)
        if f is None:raise ValueError('missing footprint '+c['footprint'])
        f.SetFPID(pcb.LIB_ID(lib,name));f.SetReference(ref);f.SetValue(c['value']);f.SetUuid(stable('footprint:'+ref))
        kp=pcb.KIID_PATH();kp.push_back(pcb.KIID(manifest['root_uuid']))
        if c['sheet']!=PROJECT:kp.push_back(pcb.KIID(str(uuid.uuid5(NS,'sheet:'+c['sheet']))))
        kp.push_back(pcb.KIID(c['uuid']));f.SetPath(kp)
        x,y,a=PLACEMENT[ref];f.SetPosition(point(x,y));f.SetOrientationDegrees(a)
        for key,value in design['components'][ref]['fields'].items():
            if key=='Footprint':continue
            f.SetField(key,value);field=f.GetField(key);field.SetVisible(False);field.SetLayer(pcb.F_Fab)
        if c['dnp']:f.SetAttributes(f.GetAttributes()|pcb.FP_DNP)
        f.Reference().SetLayer(pcb.F_Fab);f.Reference().SetPosition(point(x,y));f.Reference().SetTextSize(point(0.7,0.7));f.Reference().SetTextThickness(pcb.FromMM(0.1));f.Reference().SetTextAngle(pcb.EDA_ANGLE(0,pcb.DEGREES_T));f.Value().SetVisible(False)
        for item in list(f.GraphicalItems()):
            if isinstance(item,pcb.PCB_TEXT) and '${REFERENCE}' in item.GetText():
                f.Remove(item)

        found=set()
        for pad in f.Pads():
            n=pad.GetNumber()
            if not n:continue
            if n not in c['pins']:raise ValueError(f'{ref}.{n}: physical-only pad')
            found.add(n);pad.SetNet(b.FindNet(design['pins'][(ref,n)]))
        if found!=set(c['pins']):raise ValueError(ref+': missing physical pads')
        b.Add(f)
    mounting(b)
    text(b,'BUS READER / REV B',44.5,50.9,0.65,pcb.B_SilkS)
    text(b,'J1 BUS',20,14.5,0.7);text(b,'J2 BUS',69,14.5,0.7)
    text(b,'USB INTERLOCK REQUIRED',44.5,23.8,0.65)
    text(b,'PN532',70.75,43.7,0.65);text(b,'OLED',51.75,43.7,0.65)
    text(b,'ENC',40,43.9,0.65);text(b,'BUZZER',82,39.3,0.65)
    text(b,'TAPS DNP UNTIL QUALIFIED',23,17.2,0.6)
    plane(b,pcb.B_Cu);plane(b,pcb.F_Cu)
    add_power_routes(b);bus_routes(b)
    b.BuildConnectivity();pcb.ZONE_FILLER(b).Fill(b.Zones());save_board(b)
    b=pcb.LoadBoard(str(BOARD));b.SynchronizeNetsAndNetClasses(False)
    if session:
        if not pcb.ImportSpecctraSES(b,str(session)):raise RuntimeError('session import failed')
        finish_routing(b)
        b.BuildConnectivity();pcb.ZONE_FILLER(b).Fill(b.Zones());save_board(b)
    else:subprocess.run([sys.executable,__file__,'--export-only'],check=True)
    (OUT/'placement-assumptions.json').write_text(json.dumps(assumptions(),indent=2)+'\n')
    print(f'Wrote {BOARD}: {len(manifest["components"])} circuit references, 89 x 52 mm')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);a=ap.add_mutually_exclusive_group()
    a.add_argument('--session',type=Path,default=OUT/'routing'/ (PROJECT+'.ses'));a.add_argument('--unrouted',action='store_true')
    ap.add_argument('--export-only',action='store_true');args=ap.parse_args()
    if args.export_only:
        b=pcb.LoadBoard(str(BOARD));b.SynchronizeNetsAndNetClasses(False)
        dsn=OUT/(PROJECT+'.dsn')
        if not pcb.ExportSpecctraDSN(b,str(dsn)):raise RuntimeError('DSN export failed')
        lines=dsn.read_text().splitlines(keepends=True);lines[0]='(pcb "bus-tag-reader-rev-b"\n';dsn.write_text(''.join(lines))
        constrained_dsn(dsn)
    else:build(None if args.unrouted else args.session)
