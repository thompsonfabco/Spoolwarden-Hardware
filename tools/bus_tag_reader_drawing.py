"""Presentation-only layout for the Bus Tag Reader's generated schematics.

Coordinates use a 2.54 mm grid. The electrical component table and stable
component/pin UUIDs remain in generate_bus_tag_reader.py. This module draws
connected functional circuits without changing that table or PCB placement.
"""
from __future__ import annotations

U = 2.54

TITLES = {
    "bus-tag-reader": "Bus pass-through and receive-only tap",
    "power": "Protected 24 V branch to 5 V",
    "logic-power": "5 V to regulated 3.3 V",
    "controller": "ESP32-C3 module and boot/reset",
    "user-interface": "NFC, display, encoder and buzzer",
    "usb-service": "USB service interface",
}

# ref: x, y, two-terminal orientation (h/hf/v/vf), optional property placement.
# Every position here affects the drawing only; manifest coordinates stay fixed.
LAYOUT = {
    "J1":(18,18), "J2":(67,18), "U4":(90,31), "R20":(104,29,"h"),
    "C20":(79,16,"v","left"), "R40":(50,36,"v"), "R41":(35,36,"v","left"),
    "R42":(71,33,"h"), "R43":(71,27,"h"),
    "F1":(17,18,"h"), "D1":(31,18,"hf"), "D2":(40,26,"v"), "R1":(50,18,"h"),
    "U2":(63,43), "L1":(87,39,"h"), "R2":(92,47,"v"), "R3":(92,57,"v"),
    "R4":(46,37,"v","left"), "R5":(46,48,"v","left"),
    "C1":(12,39,"v"), "C2":(24,39,"v"), "C3":(35,39,"v"),
    "C4":(54,58,"v","left"), "C5":(77,32,"v"),
    "C6":(98,47,"v"), "C7":(109,47,"v","above"),
    "U3":(52,33), "L2":(74,32,"h"), "C8":(15,33,"v"), "C9":(28,33,"v"),
    "C10":(66,23,"v"), "C11":(87,42,"v"), "C12":(102,42,"v","left"),
    "U1":(63,34), "R21":(27,17,"v","left"), "C21":(27,27,"v"),
    "SW1":(17,27,"v"), "R22":(39,35,"h"), "SW2":(44,43,"v","left"),
    "R23":(39,30,"h"), "R24":(39,25,"h"), "C22":(85,13,"v"), "C23":(100,13,"v"),
    "J3":(19,24), "J4":(48,24), "J5":(82,24), "J6":(99,28),
    "R25":(78,51,"h"), "R26":(85,57,"v","left"), "Q1":(94,51),
    "D3":(109,37,"v"), "R27":(18,44,"v","left"), "R28":(31,44,"v"),
    "C24":(48,44,"v"), "C25":(61,44,"v"),
    "J7":(24,33), "U5":(65,28), "R30":(92,25,"h"), "R31":(92,31,"h"),
    "C26":(87,14,"v"), "R32":(87,43,"v"), "Q2":(81,53),
    "R33":(61,53,"h"), "R34":(66,61,"v","left"),
    "R35":(36,58,"v","left"), "R36":(45,63,"v"), "D4":(44,48),
    "#FLG01":(52,46), "#FLG02":(105,32), "#FLG03":(10,23), "#FLG04":(7,32),
}

SHORT_VALUES = {
    "J1":"Molex 43045-0600", "J2":"Molex 43045-0600", "U4":"THVD1450DR",
    "F1":"0.5 A fast", "R1":"0R / 10 A", "L1":"22 uH", "L2":"4.7 uH",
    "R40":"0R / DNP", "R41":"0R / DNP", "R42":"10R / DNP", "R43":"10R / DNP",
    "R27":"4.7k / DNP", "R28":"4.7k / DNP", "J7":"USB4105-GF-A",
    "D4":"TPD2EUSB30A",
}


def geometry(p):
    """Return pin geometry in mm, using y-up library coordinates."""
    ref=p["ref"]
    # Entries below use y-down drawing coordinates. Endpoint angle points into
    # the component, matching the normal KiCad library convention.
    def block(coords, hw, hh):
        return {str(k):(x*U,-y*U,a,h) for k,(x,y,a,h) in coords.items()},hw*U,hh*U
    def pin(x,y,a=0,hidden=False): return (x,y,a,hidden)
    if p["kind"]=="flag": return {"1":(0,0,90,False)},U,U
    if p["kind"] in ("r","c","d","l","switch"):
        orient=LAYOUT[ref][2]
        coords={"h":{1:pin(-2,0),2:pin(2,0,180)},
                "hf":{1:pin(2,0,180),2:pin(-2,0)},
                "v":{1:pin(0,-2,270),2:pin(0,2,90)},
                "vf":{1:pin(0,2,90),2:pin(0,-2,270)}}[orient]
        return block(coords,1,0.5)
    if ref in ("J1","J2"):
        side=7 if ref=="J1" else -7
        return block({i:pin(side,-5+2*(i-1),180 if side>0 else 0) for i in range(1,7)},5,7)
    if ref=="U4":
        return block({1:pin(8,-2,180),2:pin(-2,12,90),3:pin(0,12,90),4:pin(2,12,90),
                      5:pin(4,12,90),6:pin(-8,2),7:pin(-8,-4),8:pin(0,-11,270)},6,10)
    if ref=="U2":
        return block({1:pin(-3,11,90),2:pin(-8,-8),3:pin(-8,-1),4:pin(8,8,180),
                      5:pin(8,4,180),6:pin(-8,6),7:pin(8,-8,180),8:pin(8,-4,180),9:pin(3,11,90)},6,9)
    if ref=="U3":
        return block({1:pin(9,5,180),2:pin(-9,0),3:pin(-9,-5),4:pin(0,9,90),5:pin(9,-1,180),6:pin(9,-6,180)},7,7)
    if ref=="U1":
        coords={3:pin(0,-19,270),8:pin(-14,-14),5:pin(-14,-9),22:pin(-14,-4),23:pin(-14,1),
                19:pin(14,-14,180),20:pin(14,-11,180),6:pin(14,-7,180),18:pin(14,-4,180),
                13:pin(14,-1,180),12:pin(14,2,180),30:pin(14,6,180),26:pin(14,10,180),27:pin(14,13,180),
                16:pin(-14,5),21:pin(-14,8),31:pin(-14,11)}
        for i in p["pins"]:
            if p["names"].get(i)=="GND":coords[int(i)]=pin(0,19,90,i!="1")
            elif p["names"].get(i)=="NC":coords[int(i)]=pin(-14,14,0,i!="4")
        return block(coords,12,17)
    if ref in ("J3","J4","J5","J6"):
        count=len(p["pins"]);side=7 if ref in ("J3","J6") else -7
        return block({i:pin(side,-2*(count-1)+4*(i-1),180 if side>0 else 0) for i in range(1,count+1)},5,2*count)
    if ref in ("Q1","Q2"):
        return block({1:pin(-5,0),2:pin(0,5,90),3:pin(0,-5,270)},3,3)
    if ref=="J7":
        coords={"A4":pin(9,-16,180),"A6":pin(9,-8,180),"A7":pin(9,-4,180),
                "A5":pin(9,4,180),"B5":pin(9,8,180),"A8":pin(9,12,180),"B8":pin(9,16,180),"A1":pin(0,20,90)}
        for other,base in {"A9":"A4","B4":"A4","B9":"A4","B6":"A6","B7":"A7",
                           "A12":"A1","B1":"A1","B12":"A1","SH":"A1"}.items():
            x,y,a,_=coords[base];coords[other]=pin(x,y,a,True)
        return block(coords,7,18)
    if ref=="U5":
        return block({1:pin(10,-3,180),2:pin(10,1,180),3:pin(10,5,180),4:pin(10,9,180),
                      5:pin(-4,12,90),6:pin(4,12,90),7:pin(-10,1),8:pin(-10,-3),
                      9:pin(-6,12,90),10:pin(0,-12,270),11:pin(-4,12,90,True)},8,10)
    if ref=="D4":
        return block({1:pin(-2,-6,270),2:pin(2,-6,270),3:pin(0,6,90)},5,4)
    raise ValueError(f"No drawing geometry for {ref}")


def render(api):
    """Install drawing functions in the generator without altering part data."""
    q,n,uid,effects,prop=(api[k] for k in ("q","n","uid","effects","prop"))
    parts,flags,project,root_id=(api[k] for k in ("PARTS","FLAGS","PROJECT","ROOT_ID"))
    byref={p["ref"]:p for p in parts+flags}

    def point(ref,pad):
        p=byref[ref];g,_,_=geometry(p);x,y=LAYOUT[ref][:2];px,py,_,_=g[str(pad)]
        return (round(x+px/U,6),round(y-py/U,6))

    def symbol_def(p):
        name="P_"+p["ref"];g,hw,hh=geometry(p);kind=p["kind"];ref=p["ref"]
        physical=kind!="flag";twopart=kind in ("r","c","d","l","switch")
        s=[f'(symbol {q(name)} (pin_names (offset 0.762){" (hide yes)" if twopart or kind=="flag" else ""})'+
           (' (pin_numbers (hide yes))' if twopart or kind=='flag' else '')+
           f' (in_bom {"yes" if physical else "no"})(on_board {"yes" if physical else "no"})',
           prop("Reference",ref.rstrip("0123456789")),prop("Value",p["value"]),prop("Footprint",p["footprint"]),prop("Datasheet",p["datasheet"]),
           f'(symbol {q(name+"_0_1")}']
        def line(points,width=0.254):
            return '(polyline (pts '+''.join(f'(xy {n(x)} {n(y)})' for x,y in points)+f')(stroke(width {width})(type default))(fill(type none)))'
        def convert(x,y):
            orientation=LAYOUT[ref][2] if twopart else "h"
            return {"h":(x,y),"hf":(-x,y),"v":(y,-x),"vf":(-y,x)}[orientation]
        if kind=="flag":s.append(line([(0,0),(0,2.54),(-1.27,3.81),(0,5.08),(1.27,3.81),(0,2.54)]))
        elif kind=="c":
            for x in (-0.762,0.762):s.append(line([convert(x,-2.54),convert(x,2.54)]))
        elif kind=="d":
            s.extend([line([convert(-2.54,-2.54),convert(-2.54,2.54)]),
                      line([convert(-2.54,0),convert(2.54,-2.54),convert(2.54,2.54),convert(-2.54,0)])])
        elif kind=="l":
            for i in range(4):
                a=(-2.54+i*1.27,0);m=(a[0]+0.635,0.9);b=(a[0]+1.27,0)
                a,m,b=(convert(*v) for v in (a,m,b))
                s.append(f'(arc(start {n(a[0])} {n(a[1])})(mid {n(m[0])} {n(m[1])})(end {n(b[0])} {n(b[1])})(stroke(width 0.254)(type default))(fill(type none)))')
        elif kind=="switch":s.append(line([convert(-2.54,0),convert(2.54,2.54)]))
        elif ref in ("Q1","Q2"):
            # A recognizable N-channel MOSFET with G left, D above, S below.
            s.extend([line([(-7.62,0),(-3.81,0)]),line([(-3.81,-4.318),(-3.81,4.318)]),
                      line([(-2.54,-5.08),(-2.54,-2.54)]),line([(-2.54,-1.27),(-2.54,1.27)]),
                      line([(-2.54,2.54),(-2.54,5.08)]),line([(-2.54,3.81),(0,3.81),(0,7.62)]),
                      line([(-2.54,-3.81),(0,-3.81),(0,-7.62)]),line([(-2.54,0),(0,0),(0,-3.81)]),
                      line([(-1.27,-0.635),(-2.54,0),(-1.27,0.635)])])
        else:
            if twopart:
                corners=[convert(-2.54,-1.016),convert(2.54,1.016)]
                x1,y1=corners[0];x2,y2=corners[1]
            else:x1,y1,x2,y2=-hw,hh,hw,-hh
            s.append(f'(rectangle(start {n(x1)} {n(y1)})(end {n(x2)} {n(y2)})(stroke(width 0.254)(type default))(fill(type background)))')
        s.extend([')',f'(symbol {q(name+"_1_1")}'])
        for num,(x,y,a,hidden) in g.items():
            length=0 if kind=="flag" else (4.318 if kind=="c" else 2.54 if twopart else 5.08)
            pname=p["names"].get(num,num)
            if ref=="J7":pname={"A4":"VBUS","A6":"D+","A7":"D-","A5":"CC1","B5":"CC2","A1":"GND"}.get(num,pname)
            s.append(f'(pin {p["types"].get(num,"passive")} line(at {n(x)} {n(y)} {a})(length {n(length)})'+
                     ('(hide yes)' if hidden else '')+f'(name {q(pname)} {effects(1.27)})(number {q(num)} {effects(1.27)}))')
        return '\n'.join(s+['))'])

    def ground_def():
        return '(symbol "GND" (power global)(pin_numbers(hide yes))(pin_names(offset 0)(hide yes))(in_bom no)(on_board no)'+prop('Reference','#PWR')+prop('Value','GND')+\
            '(symbol "GND_0_1"(polyline(pts(xy 0 0)(xy 0 -1.27)(xy 1.27 -1.27)(xy 0 -2.54)(xy -1.27 -1.27)(xy 0 -1.27))(stroke(width 0)(type default))(fill(type none))))'+\
            '(symbol "GND_1_1"(pin power_in line(at 0 0 270)(length 0)(name ""(effects(font(size 1.27 1.27))))(number "1"(effects(font(size 1.27 1.27)))))))'

    class Canvas:
        def __init__(self,sheet):self.sheet=sheet;self.items=[];self.seq=0;self.grounds=0;self.netlabels=set();self.segments=[];self.dots=set()
        def key(self,kind):self.seq+=1;return uid(f'drawing:{self.sheet}:{kind}:{self.seq}')
        def resolve(self,p):return point(*p) if isinstance(p[0],str) else p
        def wire(self,net,*points):
            pts=[self.resolve(p) for p in points]
            for a,b in zip(pts,pts[1:]):
                if a==b:continue
                self.segments.append((net,a,b))
                self.items.append(f'(wire(pts(xy {n(a[0]*U)} {n(a[1]*U)})(xy {n(b[0]*U)} {n(b[1]*U)}))(stroke(width 0)(type default))(uuid {self.key("wire")}))')
        def dot(self,x,y):self.dots.add((x,y))
        def label(self,net,x,y,angle=0):
            self.netlabels.add(net)
            self.items.append(f'(global_label {q(net)}(shape passive)(at {n(x*U)} {n(y*U)} {angle}) {effects(1.27,"left" if angle==0 else "right")}(uuid {self.key("label")}))')
        def power(self,net,x,y):
            # One compact global label on a short supply stub preserves the
            # established exact net names used by the board and checker.
            self.wire(net,(x,y),(x,y-2));self.label(net,x,y-2)
        def ground(self,x,y):
            self.grounds+=1;ref=f'#PWR{list(TITLES).index(self.sheet)+1}{self.grounds:02d}'
            path='/'+root_id+('' if self.sheet==project else '/'+uid('sheet:'+self.sheet))
            self.items.append(f'(symbol(lib_id "bus_tag_reader:GND")(at {n(x*U)} {n(y*U)} 0)(unit 1)(in_bom no)(on_board no)(dnp no)(uuid {uid("ground:"+ref)})'+
                prop('Reference',ref,x*U,(y+3)*U)+prop('Value','GND',x*U,(y+2)*U,False)+
                f'(pin "1"(uuid {uid("groundpin:"+ref)}))(instances(project {q(project)}(path {q(path)}(reference {q(ref)})(unit 1)))))')
        def text(self,x,y,text,size=1.27):
            self.items.append(f'(text {q(text)}(at {n(x*U)} {n(y*U)} 0){effects(size,"left top")}(uuid {self.key("text")}))')
        def finish(self):
            # A dot only at explicitly intended branch points. Wire crossings
            # without a dot stay separate, including connector pairs and buses.
            for x,y in sorted(self.dots):
                self.items.append(f'(junction(at {n(x*U)} {n(y*U)})(diameter 0)(color 0 0 0 0)(uuid {self.key("junction")}))')
            return self.items

    def displayed_value(p):
        if p['ref'] in SHORT_VALUES:return SHORT_VALUES[p['ref']]
        val=p['value'].replace(' X7R','').replace(' 1%','')
        return val

    def instance(p,sheet):
        ref=p['ref'];x,y=LAYOUT[ref][:2];g,hw,hh=geometry(p);physical=p['kind']!='flag';twopart=p['kind'] in ('r','c','d','l','switch')
        path='/'+root_id+('' if sheet==project else '/'+uid('sheet:'+sheet))
        s=[f'(symbol(lib_id "bus_tag_reader:P_{ref}")(at {n(x*U)} {n(y*U)} 0)(unit 1)(in_bom {"yes" if physical else "no"})(on_board {"yes" if physical else "no"})(dnp {"yes" if p["dnp"] else "no"})(uuid {p["uuid"]})',
           prop('Reference',ref),prop('Value',p['value']),prop('Footprint',p['footprint']),prop('Datasheet',p['datasheet'])]
        for key,field in [('vmax','Vmax'),('imax','Imax'),('note','Design_note'),('mpn','MPN'),('manufacturer','manufacturer'),('lcsc','lcsc'),('rating_note','rating_note')]:
            if p.get(key):s.append(prop(field,p[key]))
        for pad in g:s.append(f'(pin {q(pad)}(uuid {uid(ref+":pin:"+pad)}))')
        s.append(f'(instances(project {q(project)}(path {q(path)}(reference {q(ref)})(unit 1)))))')
        if physical:
            # Readable visible captions are separate graphic text. The actual
            # Value and procurement properties remain byte-for-byte unchanged.
            side=LAYOUT[ref][3] if len(LAYOUT[ref])>3 else ''
            if twopart and side=='above':
                tx=x;ty=y-5.5;justify=''
            elif twopart and LAYOUT[ref][2].startswith('v'):
                tx=x-2 if side=='left' else x+2;ty=y-0.7;justify='right' if side=='left' else 'left'
            elif ref in ('Q1','Q2'):
                tx=x+3;ty=y-0.8;justify='left'
            elif ref=='D4':tx=x+5;ty=y+6;justify='left'
            elif ref=='R43':tx=x+3;ty=y-3.1;justify='left'
            elif ref=='U1':tx=x+5;ty=y-hh/U-4;justify='left'
            elif ref in ('U4','U2','U3','U5'):
                tx=x-3;ty=y-hh/U-4;justify='right'
            else:tx=x;ty=y-hh/U-4 if not twopart else y-3.1;justify=''
            for idx,text in enumerate((ref,displayed_value(p))):
                s.append(f'(text {q(text)}(at {n(tx*U)} {n((ty+idx*1.5)*U)} 0){effects(1.27,justify)}(uuid {uid(ref+":caption:"+str(idx))}))')
        used=set()
        for num,(px,py,_,_) in g.items():
            ax,ay=x*U+px,y*U-py
            if (ax,ay) in used:continue
            used.add((ax,ay))
            if p['pins'][num] is None:s.append(f'(no_connect(at {n(ax)} {n(ay)})(uuid {uid(ref+":nc:"+num)}))')
        return '\n'.join(s)

    def root(c):
        c.text(7,5,'BUS PASS-THROUGH + RECEIVE-ONLY TAP',1.8)
        for i in range(1,7):
            a=point('J1',i);b=point('J2',i);net=f'RAW_BUS_{i}'
            c.wire(net,a,b);c.label(net,30,a[1])
        c.wire('RAW_BUS_3',(50,17),('R40',1));c.dot(50,17)
        c.wire('RAW_BUS_2',(35,15),('R41',1));c.dot(35,15)
        c.wire('BUS_24V',('R40',2),(50,42));c.label('BUS_24V',50,42)
        c.wire('GND',('R41',2),(35,41));c.ground(35,41)
        c.wire('RAW_BUS_1',(55,13),(55,27),('R43',1));c.dot(55,13)
        c.wire('RAW_BUS_6',(58,23),(58,33),('R42',1));c.dot(58,23)
        c.wire('BUS_A',('R42',2),('U4',6));c.label('BUS_A',76,33)
        c.wire('BUS_B',('R43',2),('U4',7));c.label('BUS_B',76,27)
        c.wire('BUS_RO',('U4',1),('R20',1));c.wire('BUS_RO',(100,29),(100,32));c.dot(100,29);c.label('BUS_RO',100,32,180)
        c.wire('BUS_RX',('R20',2),(109,29));c.label('BUS_RX',109,29,180)
        c.wire('3V3',('U4',8),(90,12),(79,12),('C20',1));c.power('3V3',90,12)
        c.wire('GND',('C20',2),(79,21));c.ground(79,21)
        for pad in (2,3,4,5):
            x,y=point('U4',pad);c.wire('GND',(x,y),(x,46));c.dot(x,46)
        c.wire('GND',(88,46),(94,46));c.ground(90,46)
        c.text(7,48,'All six contacts pass directly from J1 to J2. Contacts 4/5 have no local branch.\nR40-R43 remain DNP until cable orientation, numbering and polarity are measured.\nReceiver /RE, DE and D are wired to GND; firmware cannot transmit on this bus.')
        for i,child in enumerate(k for k in TITLES if k!=project):
            x=7+i*21;y=59;name={'power':'24 V to 5 V','logic-power':'3.3 V supply','controller':'ESP32-C3','user-interface':'User interface','usb-service':'USB service'}[child]
            c.items.append(f'(sheet(at {n(x*U)} {n(y*U)})(size {n(19*U)} {n(4*U)})(stroke(width 0.254)(type default))(fill(color 0 0 0 0))(uuid {uid("sheet:"+child)})'+
                f'(property "Sheetname" {q(name)}(at {n(x*U)} {n((y-1)*U)} 0){effects(1.27,"left bottom")})'+
                f'(property "Sheetfile" {q(child+".kicad_sch")}(at {n(x*U)} {n((y+5)*U)} 0)(hide yes){effects(1.27)})'+
                f'(instances(project {q(project)}(path "/{root_id}"(page {q(i+2)})))))')
        c.items.append('(sheet_instances(path "/"(page "1")))')

    def power(c):
        c.text(7,6,'PROTECTED LOCAL POWER: 24 V TO 5 V',1.8)
        c.text(7,9,'The pass-through supply does not pass through F1. All protection here belongs to the local branch.')
        c.wire('BUS_24V',(8,18),('F1',1));c.label('BUS_24V',8,18)
        c.wire('24V_FUSED',('F1',2),('D1',2));c.label('24V_FUSED',22,18)
        c.wire('24V_CLAMPED',('D1',1),('R1',1));c.wire('24V_CLAMPED',(42,18),(42,15));c.dot(42,18);c.label('24V_CLAMPED',42,15)
        c.wire('24V_CLAMPED',(40,18),('D2',1));c.dot(40,18)
        c.wire('GND',('D2',2),(40,28));c.ground(40,28)
        c.wire('VIN_BUCK',('R1',2),(53,18),(53,35),('U2',2));c.label('VIN_BUCK',53,21)
        c.wire('VIN_BUCK',(7,32),(53,32));c.dot(53,32)
        for ref in ('C1','C2','C3'):
            x,y=point(ref,1);c.wire('VIN_BUCK',(x,32),(x,y));c.dot(x,32)
            x,y=point(ref,2);c.wire('GND',(x,y),(x,45));c.ground(x,45)
        c.wire('VIN_BUCK',(46,32),('R4',1));c.dot(46,32)
        c.wire('EN_5V',('R4',2),(46,42),('U2',3));c.label('EN_5V',48,42)
        c.wire('EN_5V',(46,42),('R5',1));c.dot(46,42)
        c.wire('GND',('R5',2),(46,53));c.ground(46,53)
        c.wire('VCC_5V',('U2',6),(54,49),('C4',1));c.label('VCC_5V',54,53)
        c.wire('GND',('C4',2),(54,63));c.ground(54,63)
        c.wire('BOOT_5V',('U2',7),(73,35),(73,28),(77,28),('C5',1));c.label('BOOT_5V',77,28)
        c.wire('SW_5V',('U2',8),('L1',1));c.label('SW_5V',79,39)
        c.wire('SW_5V',('C5',2),(77,39));c.dot(77,39)
        c.wire('5V_LOCAL',('L1',2),(109,39));c.label('5V_LOCAL',109,39,180)
        for ref in ('C6','C7','R2'):
            x,y=point(ref,1);c.wire('5V_LOCAL',(x,39),(x,y));c.dot(x,39)
        for ref in ('C6','C7'):
            x,y=point(ref,2);c.wire('GND',(x,y),(x,53));c.ground(x,53)
        c.wire('FB_5V',('R2',2),(92,52),('R3',1));c.dot(92,52)
        c.wire('FB_5V',('U2',5),(76,47),(76,52),(92,52));c.label('FB_5V',85,52)
        c.wire('GND',('R3',2),(92,61));c.ground(92,61)
        c.wire('GND',('U2',1),(60,57),(66,57),('U2',9));c.ground(63,57);c.dot(63,57)
        c.text(7,57,'U2: 65 V, 1 A buck\nR4/R5 set nominal 18.5 V UVLO.\nR2/R3 set nominal 5.02 V.')
        c.text(7,66,'C1-C3 belong at VIN/PGND; keep the U2 switch loop compact.\nF1 requires its qualified 235 +/- 5 C assembly profile. See power-design.md.')

    def logic(c):
        c.text(8,8,'REGULATED 3.3 V SUPPLY',1.8)
        c.text(8,12,'Powers the ESP32-C3, PN532, OLED and receive-only transceiver. USB VBUS is not a supply source.')
        c.wire('5V_LOCAL',(10,23),(39,23),(39,28),('U3',3));c.label('5V_LOCAL',10,23)
        c.wire('5V_LOCAL',('U3',2),(39,33),(39,28));c.dot(39,28)
        for ref in ('C8','C9'):
            x,y=point(ref,1);c.wire('5V_LOCAL',(x,23),(x,y));c.dot(x,23)
            x,y=point(ref,2);c.wire('GND',(x,y),(x,40));c.ground(x,40)
        c.wire('BOOT_3V3',('U3',6),(63,27),(63,19),(66,19),('C10',1));c.label('BOOT_3V3',66,19)
        c.wire('SW_3V3',('U3',5),('L2',1));c.label('SW_3V3',67,32)
        c.wire('SW_3V3',('C10',2),(66,32));c.dot(66,32)
        c.wire('3V3',('L2',2),(105,32));c.label('3V3',105,32,180)
        c.wire('3V3',('U3',1),(82,38),(82,32));c.dot(82,32)
        for ref in ('C11','C12'):
            x,y=point(ref,1);c.wire('3V3',(x,32),(x,y));c.dot(x,32)
            x,y=point(ref,2);c.wire('GND',(x,y),(x,48));c.ground(x,48)
        c.wire('GND',('U3',4),(52,48));c.ground(52,48);c.dot(52,46)
        c.text(8,53,'U3 is the fixed 3.3 V version: FB senses the output directly and EN follows 5V_LOCAL.\nInput ceramic capacitors belong close to VIN/GND. Keep the bootstrap and SW loops short.\nThe 2 A regulator rating is not an authorization to draw 2 A from the printer bus.')
        c.text(8,63,'Prototype checks: rail startup, Wi-Fi / NFC load transients, ripple, thermal rise and brownout behavior.\nPower source and load-budget details: power-design.md.')

    def controller(c):
        c.text(7,5,'ESP32-C3 MODULE + BOOT / RESET',1.8)
        c.wire('3V3',('U1',3),(63,7),(100,7));c.label('3V3',63,7)
        for ref in ('C22','C23'):
            x,y=point(ref,1);c.wire('3V3',(x,7),(x,y));c.dot(x,7)
            x,y=point(ref,2);c.wire('GND',(x,y),(x,18));c.ground(x,18)
        c.wire('GND',('U1',1),(63,56));c.ground(63,56)
        c.power('3V3',27,15)
        c.wire('CHIP_EN',('R21',2),(27,20),('U1',8));c.label('CHIP_EN',47,20,180)
        c.wire('CHIP_EN',(17,20),(27,20));c.dot(27,20)
        for ref in ('C21','SW1'):
            x,y=point(ref,1);c.wire('CHIP_EN',(x,20),(x,y));c.dot(x,20)
            x,y=point(ref,2);c.wire('GND',(x,y),(x,33));c.ground(x,33)
        c.wire('3V3',(34,23),(34,35));c.label('3V3',34,23)
        for ref,pad,net in [('R24',5,'STRAP_IO2'),('R23',22,'STRAP_IO8'),('R22',23,'BOOT_IO9')]:
            x,y=point(ref,1);c.wire('3V3',(34,y),(x,y));c.dot(34,y)
            c.wire(net,(ref,2),('U1',pad));c.label(net,48,point(ref,2)[1],180)
        c.wire('BOOT_IO9',(44,35),('SW2',1));c.dot(44,35)
        c.wire('GND',('SW2',2),(44,48));c.ground(44,48)
        for pad,net in [(19,'SDA'),(20,'SCL'),(6,'ENC_CLK'),(18,'ENC_DT'),(13,'ENC_SW'),(12,'BUZZER'),(30,'BUS_RX'),(26,'USB_DM_MCU'),(27,'USB_DP_MCU')]:
            x,y=point('U1',pad);c.wire(net,(x,y),(84,y));c.label(net,84,y,180)
        c.text(7,58,'Application GPIO: SDA 5, SCL 6, encoder 3/4/1, buzzer 0 and receive-only bus RX 20.\nGPIO2/8/9 are boot straps. Native USB uses GPIO18/19; GPIO21 remains unconnected.\nAll module GND pads are stacked at the visible GND pin; package NC pads are also stacked.\nThe EdgeMount footprint preserves the official antenna copper keepout.')

    def ui(c):
        c.text(7,5,'EXTERNAL MODULES + BUZZER DRIVER',1.8)
        c.wire('GND',('J3',1),('J4',1));c.ground(33,18);c.dot(33,18)
        c.wire('3V3',('J3',2),('J4',2));c.label('3V3',33,22)
        c.wire('SDA',('J3',3),(30,26),(34,30),('J4',4));c.label('SDA',27,26)
        c.wire('SCL',('J3',4),(30,30),(34,26),('J4',3));c.label('SCL',35,26)
        for ref,net in [('R27','SDA'),('R28','SCL')]:
            x,y=point(ref,1);c.power('3V3',x,y)
            x,y=point(ref,2);c.wire(net,(x,y),(x,50));c.label(net,x,50)
        c.wire('3V3',(48,39),(61,39));c.label('3V3',48,39)
        for ref in ('C24','C25'):
            x,y=point(ref,1);c.wire('3V3',(x,39),(x,y))
            x,y=point(ref,2);c.wire('GND',(x,y),(x,50));c.ground(x,50)
        for pad,net in [(1,'ENC_CLK'),(2,'GND'),(3,'ENC_DT'),(4,'ENC_SW'),(5,'3V3')]:
            x,y=point('J5',pad);c.wire(net,(x,y),(71,y));c.label(net,71,y)
        c.wire('5V_LOCAL',('J6',1),(109,26),('D3',1));c.label('5V_LOCAL',109,26,180)
        c.wire('BZ_MINUS',('J6',2),(107,30),(107,43),(94,43),('Q1',3));c.label('BZ_MINUS',102,43)
        c.wire('BZ_MINUS',('D3',2),(109,43),(107,43));c.dot(107,43)
        c.wire('BUZZER',(72,51),('R25',1));c.label('BUZZER',72,51)
        c.wire('BZ_GATE',('R25',2),('Q1',1));c.label('BZ_GATE',81,51)
        c.wire('BZ_GATE',(85,51),('R26',1));c.dot(85,51)
        c.wire('GND',('Q1',2),(94,61));c.ground(94,61)
        c.wire('GND',('R26',2),(85,61));c.ground(85,61)
        c.text(7,57,'J3: GND, 3V3, SDA, SCL. J4 deliberately retains GND, 3V3, SCL, SDA.\nPN532 IRQ/RSTO are unconnected; the module must be set to I2C.\nR27/R28 stay DNP until installed module pull-ups are measured.\nEC11 switch is active high. J6 expects a passive magnetic buzzer, + on pin 1.')

    def usb(c):
        c.text(7,5,'USB SERVICE: DATA ONLY, BUS POWER REQUIRED',1.8)
        c.wire('USB_VBUS',('J7','A4'),(52,17),(52,53),('R33',1));c.label('USB_VBUS',50,17)
        c.wire('USB_DP_HOST',('J7','A6'),('U5',8));c.label('USB_DP_HOST',34,25)
        c.wire('USB_DM_HOST',('J7','A7'),('U5',7));c.label('USB_DM_HOST',34,29)
        c.wire('USB_DP_HOST',(42,25),('D4',1));c.dot(42,25)
        c.wire('USB_DM_HOST',(46,29),('D4',2));c.dot(46,29)
        c.wire('GND',('D4',3),(44,57));c.ground(44,57)
        c.wire('GND',('J7','A1'),(24,56));c.ground(24,56)
        c.wire('USB_CC1',('J7','A5'),(35,37),(35,56),(36,56),('R35',1));c.label('USB_CC1',34,37)
        c.wire('USB_CC2',('J7','B5'),(37,41),(37,60),(45,60),('R36',1));c.label('USB_CC2',36,41)
        for ref in ('R35','R36'):
            x,y=point(ref,2);c.wire('GND',(x,y),(x,y+2));c.ground(x,y+2)
        c.wire('3V3',('U5',10),(65,10),(87,10),('C26',1));c.label('3V3',65,10)
        c.wire('GND',('C26',2),(87,19));c.ground(87,19)
        c.wire('GND',('U5',9),(59,43),(61,43),('U5',5));c.ground(61,45);c.wire('GND',(61,43),(61,45));c.dot(61,43)
        c.wire('USB_DP_SWITCH',('U5',1),('R30',1));c.label('USB_DP_SWITCH',77,25)
        c.wire('USB_DM_SWITCH',('U5',2),(76,29),(76,31),('R31',1));c.label('USB_DM_SWITCH',77,31)
        for ref,net in [('R30','USB_DP_MCU'),('R31','USB_DM_MCU')]:
            x,y=point(ref,2);c.wire(net,(x,y),(96,y));c.label(net,96,y)
        c.wire('USB_OE_N',('U5',6),(69,46),(81,46),('Q2',3));c.label('USB_OE_N',74,46)
        c.wire('USB_OE_N',('R32',2),(87,48),(81,48));c.dot(81,48)
        x,y=point('R32',1);c.power('3V3',x,y)
        c.wire('USB_VBUS_GATE',('R33',2),('Q2',1));c.label('USB_VBUS_GATE',67,53)
        c.wire('USB_VBUS_GATE',(66,53),('R34',1));c.dot(66,53)
        c.wire('GND',('R34',2),(66,65));c.ground(66,65)
        c.wire('GND',('Q2',2),(81,61));c.ground(81,61)
        c.text(7,70,'Host VBUS enables U5 through Q2; R32 disables the paths when the host is absent.\nVBUS reaches only the gate-sense resistor. U5 provides powered-off isolation.\nNo USB power feeds the local rails; bus power is required for flashing.')

    drawers={project:root,'power':power,'logic-power':logic,'controller':controller,'user-interface':ui,'usb-service':usb}
    def sheet_text(name):
        pp=[p for p in parts+flags if p['sheet']==name]
        sid=root_id if name==project else uid('document:'+name)
        c=Canvas(name);drawers[name](c)
        s=[f'(kicad_sch(version 20260101)(generator "eeschema")(generator_version "10.0")(uuid {sid})(paper "A4")',
           f'(title_block(title {q(TITLES[name])})(rev "A - PROTOTYPE")(company "Spoolwarden")(comment 1 "Bus Tag Reader - validation pending"))','(lib_symbols']
        for p in pp:s.append(symbol_def(p).replace(f'(symbol "P_{p["ref"]}"',f'(symbol "bus_tag_reader:P_{p["ref"]}"',1))
        s.append(ground_def().replace('(symbol "GND"','(symbol "bus_tag_reader:GND"',1));s.append(')')
        s.extend(instance(p,name) for p in pp);s.extend(c.finish());s.append('(embedded_fonts no))')
        return '\n'.join(s)+'\n'
    return symbol_def,ground_def,sheet_text
