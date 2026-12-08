"""Conservative autorouter-only constraints for the Rev B physical layout.

KiCad's native DSN export does not preserve the project's board-edge rule.
It also treats a regulator's narrow feedback sense trace as an attractive
attachment point for other loads on that rail. The physical PCB keeps these
correct same-net traces. Only the router's working model replaces them with
obstacles and omits the already-connected sense pins from its worklist.
SES exports contain only newly routed copper; the original fixed PCB copper
therefore remains unchanged on import. Final KiCad DRC/parity is authoritative.
"""
import json
import math
import re


def constrained_dsn(path):
    raw=path.read_text()
    guards=[];protected=[]
    for layer in ('F.Cu','B.Cu'):
        for name,box in [('front',(0,-500,89000,0)),('back',(0,-52000,89000,-51500)),
                         ('left',(0,-52000,500,0)),('right',(88500,-52000,89000,0))]:
            guards.append(f'    (keepout "edge_{name}_{layer}" (rect {layer} {" ".join(map(str,box))}))\n')
    wire=re.compile(r'^    \(wire \(path F\.Cu (\d+(?:\.\d+)?)\s+([^\n]+?)\)\(net (BUS_5V|3V3_PERIPH)\)\(type fix\)\)\n',re.M)
    def replace(match):
        width=float(match.group(1));net=match.group(3)
        if (net,width) not in [('BUS_5V',250),('3V3_PERIPH',200)]:return match.group(0)
        coords=list(map(float,match.group(2).split()));points=list(zip(coords[0::2],coords[1::2]))
        protected.append({'net':net,'layer':'F.Cu','width_mm':width/1000,
                          'points_mm':[[x/1000,-y/1000] for x,y in points]})
        for start,end in zip(points,points[1:]):
            x,y=start;dx=end[0]-x;dy=end[1]-y;length=math.hypot(dx,dy)
            if not length:continue
            ux,uy=dx/length,dy/length;half=width/2+1
            corners=[(x-ux*half-uy*half,y-uy*half+ux*half),
                     (end[0]+ux*half-uy*half,end[1]+uy*half+ux*half),
                     (end[0]+ux*half+uy*half,end[1]+uy*half-ux*half),
                     (x-ux*half+uy*half,y-uy*half-ux*half)]
            numbers=' '.join(f'{v:.3f}' for q in corners for v in q)
            guards.append(f'    (keepout "sense_guard_{len(guards)}" (polygon F.Cu 0 {numbers}))\n')
        return ''
    raw=wire.sub(replace,raw)
    if not protected or {p['net'] for p in protected}!={'BUS_5V','3V3_PERIPH'}:
        raise ValueError('Both manual rail-sense branches must be identified')
    # These pins are already connected by the preserved manual sense copper.
    # Removing them only from the router worklist prevents redundant fanout.
    for pin in ('R2-1','U3-1'):
        pattern=re.compile(r'(\(pins[^)]*?)\b'+pin+r'\b([^)]*\))')
        raw,count=pattern.subn(lambda m:m.group(1)+m.group(2),raw)
        if count!=1:raise ValueError('Expected one router pin '+pin)
    # Layer names must be declared before these areas: Freerouting parses
    # structure children sequentially and otherwise discards the obstacles.
    marker='    (plane GND '
    if marker not in raw:raise ValueError('Expected ground plane after layer definitions')
    raw=raw.replace(marker,''.join(guards)+marker,1)
    path.write_text(raw)
    audit={'note':'Router-only barriers; actual feedback copper is preserved in PCB',
           'edge_guard_width_mm':0.5,'omitted_already_routed_pins':['R2.1','U3.1'],
           'protected_sense_paths':protected}
    (path.parent/'routing'/'routing-input-constraints.json').write_text(json.dumps(audit,indent=2)+'\n')
