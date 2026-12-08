#!/usr/bin/env python3
"""Rebuild the unqualified Rev B guard from parameters.json (CadQuery 2.7).

Actual editable geometry is supplied, but rectangular reference gauges and
nominal clearances do not establish electrical contact exclusion or print fit.
All local outputs are generated beside this script. No printer connection.
"""
from pathlib import Path
from collections import Counter
import struct
import json
import math
import hashlib
import cadquery as cq

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "parameters.json").read_text())


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1-x0, y1-y0, z1-z0, cq.Vector(x0, y0, z0))


def cylinder_z(x, y, z0, z1, r):
    return cq.Solid.makeCylinder(r, z1-z0, cq.Vector(x, y, z0))


def cylinder_y(x, z, y0, y1, r):
    return cq.Solid.makeCylinder(r, y1-y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def prism_y(x, z, y0, y1, radius, sides=6):
    points = [cq.Vector(x+radius*math.cos(a*math.tau/sides), y0,
                        z+radius*math.sin(a*math.tau/sides)) for a in range(sides)]
    wire = cq.Wire.makePolygon(points+[points[0]])
    return cq.Solid.extrudeLinear(wire, [], cq.Vector(0, y1-y0, 0))


def prism_z(x, y, z0, z1, radius, sides=6):
    points = [cq.Vector(x+radius*math.cos(a*math.tau/sides),
                        y+radius*math.sin(a*math.tau/sides), z0) for a in range(sides)]
    wire = cq.Wire.makePolygon(points+[points[0]])
    return cq.Solid.extrudeLinear(wire, [], cq.Vector(0, 0, z1-z0))


def fused(parts):
    return parts[0].fuse(*parts[1:]).clean()


def aperture(x, z, width, height, y0=-11, y1=0):
    return box(x-width/2, x+width/2, y0, y1, z-height/2, z+height/2)


def fixed_ports():
    a, s = P['port_axes'], P['slider']
    return [aperture(a[k], a['bus_z_candidate'], s['bus_window_width'], s['bus_window_height'])
            for k in ['J1_x','J2_x']] + [aperture(a['USB_x'], a['usb_z_candidate'],
                                      s['usb_window_width'], s['usb_window_height'])]


def rear_frame():
    f, r = P['frame'], P['retainer']
    parts = [box(f['x_min'], f['x_max'], -4, -1, f['z_min'], f['z_max']),
             box(f['x_min'], f['left_guide_inner_x'], -7, -3.9, f['z_min'], f['z_max']),
             box(f['right_guide_inner_x'], f['x_max'], -7, -3.9, f['z_min'], f['z_max']),
             box(5, 84, -7, -3.9, f['z_min'], f['lower_stop_z']),
             box(5, 84, -7, -3.9, f['upper_stop_z'], f['z_max'])]
    for x in [5.375,83.625]:
        parts += [box(x-4, x+4, -1.1, 12.25, -6, -3.2),
                  cylinder_z(x,8.25,-3.2,-1.6,2.5)]
    for x in r['key_x']:
        parts.append(box(x-2.5,x+2.5,-1.1,15.5,r['support_z_min'],r['support_z_max']))
    shape = fused(parts)
    for hole in fixed_ports(): shape = shape.cut(hole)
    for x in r['key_x']:
        shape = shape.cut(aperture(x,r['key_z'],r['release_window_width'],r['release_window_height']))
        shape = shape.cut(cylinder_z(x,12.5,9,13,1.1))
        shape = shape.cut(prism_z(x,12.5,9.4,11.3,2.4))
    for x in [5.375,83.625]:
        shape = shape.cut(cylinder_z(x,8.25,-7,0,1.1))
        shape = shape.cut(prism_z(x,8.25,-6.1,-4.2,2.4))
    for x in f['cover_fastener_x']:
        for z in f['cover_fastener_z']:
            shape = shape.cut(cylinder_y(x,z,-11,0,1.1))
            shape = shape.cut(prism_y(x,z,-2.8,-.9,2.4))
    return shape.clean()


def front_cover():
    f, t, r = P['frame'], P['thumb'], P['retainer']
    shape = box(f['x_min'],f['x_max'],-10,-7,f['z_min'],f['z_max'])
    for hole in fixed_ports(): shape = shape.cut(hole)
    q = P['slider']['assembly_q']
    shape = shape.cut(aperture(t['x'], t['bus_z']+8, t['slot_width'],20))
    shape = shape.cut(aperture(t['x'], t['bus_z']+q,
                              t['release_window_width'], t['release_window_height']))
    for x in r['key_x']:
        shape = shape.cut(aperture(x,r['key_z'],r['release_window_width'],r['release_window_height'],-8.2,-6.9))
    for x in f['cover_fastener_x']:
        for z in f['cover_fastener_z']: shape = shape.cut(cylinder_y(x,z,-11,-6,1.1))
    return shape.clean()


def slider():
    s, a, t, r = P['slider'], P['port_axes'], P['thumb'], P['retainer']
    shape = box(s['x_min'],s['x_max'],s['y_front'],s['y_back'],s['z_min'],s['z_max'])
    for key in ['J1_x','J2_x']:
        shape = shape.cut(aperture(a[key],a['bus_z_candidate'],s['bus_window_width'],s['bus_window_height']))
    shape = shape.cut(aperture(a['USB_x'],a['usb_z_candidate']-s['travel'],s['usb_window_width'],s['usb_window_height']))
    for x in r['key_x']:
        middle = r['key_z']-s['travel']/2
        shape = shape.cut(aperture(x,middle,r['slot_width'],s['travel']+3))
        shape = shape.cut(aperture(x,r['key_z']-s['assembly_q'],r['release_window_width'],r['release_window_height']))
    stem = box(t['x']-t['stem_width']/2,t['x']+t['stem_width']/2,
               -12.7,s['y_front']+.1,t['bus_z']-t['stem_height']/2,t['bus_z']+t['stem_height']/2)
    head = box(t['x']-t['head_width']/2,t['x']+t['head_width']/2,
               t['front_y'],t['head_back_y'],t['bus_z']-t['head_height']/2,t['bus_z']+t['head_height']/2)
    return fused([shape,stem,head])


def retainer():
    r, c = P['retainer'], P['controller']
    top = c['socket_height_candidate']+c['male_spacer_height_candidate']+c['pcb_thickness_candidate']
    parts = [box(29,60,r['bridge_y_min'],r['bridge_y_max'],r['bridge_z_min'],r['bridge_z_max'])]
    for x in r['key_x']:
        parts.append(box(x-2.5,x+2.5,r['bridge_y_min'],r['bridge_y_max'],r['support_z_max'],r['bridge_z_min']+.1))
        parts.append(box(x-r['stem_width']/2,x+r['stem_width']/2,r['head_y_back'],r['bridge_y_min']+.1,
                         r['key_z']-r['stem_height']/2,r['key_z']+r['stem_height']/2))
        parts.append(box(x-r['head_width']/2,x+r['head_width']/2,r['head_y_front'],r['head_y_back']+.1,
                         r['key_z']-r['head_height']/2,r['key_z']+r['head_height']/2))
    for x0,x1 in [(34.7,36.2),(52.8,54.3)]:
        parts.append(box(x0,x1,r['bridge_y_min'],r['bridge_y_max'],top+c['retainer_lift_gap_candidate'],r['bridge_z_min']+.1))
    shape = fused(parts)
    for x in r['key_x']: shape = shape.cut(cylinder_z(x,12.5,11,21,1.1))
    return shape.clean()


def references():
    a,c = P['port_axes'],P['controller']
    board = box(0,89,0,52,-1.6,0)
    for h in P['holes']: board=board.cut(cylinder_z(h['x'],h['y'],-2,.1,h['drill']/2))
    module_bottom=c['socket_height_candidate']+c['male_spacer_height_candidate']
    module=box(35.5,53.5,0,22.5,module_bottom,module_bottom+c['pcb_thickness_candidate'])
    sockets=[]
    for x in [36.88,52.12]:
        sockets.append(box(x-1.27,x+1.27,1.10,21.42,0,c['socket_height_candidate']))
        sockets.append(box(x-1.27,x+1.27,1.10,21.42,c['socket_height_candidate'],module_bottom))
    usb=box(40,49,0,7,a['usb_z_candidate']-1.5,a['usb_z_candidate']+1.5)
    headers=[]
    for k in ['J1_x','J2_x']:
        x=a[k]
        h=box(x-6.575,x+6.575,0,9.91,0,10)
        h=h.cut(aperture(x,a['bus_z_candidate'],9.85,7,-.1,3))
        headers.append(h)
    return {'PCB_reference':board.clean(),'module_reference':module,'socket_references':cq.Compound.makeCompound(sockets),
            'USB_shell_reference':usb,'header_references':cq.Compound.makeCompound(headers)}


def common_volume(a,b):
    return max(0.0,a.intersect(b).Volume())


def check(parts, refs):
    checks={'status':'NOMINAL_CAD_CHECKS_ONLY', 'physical_interlock_validated':False,
            'input':'parameters.json','cadquery_version':cq.__version__,'solids':{},'assembled_collisions':[],
            'gauge_exclusion':[],'retainer_release':[],'front_cover_release':[],
            'limitations':['Reference gauges are not cables.','No first-contact, last-break, tilted insertion, force, wear or actual manufacturing tolerance validation.',
                           'No electrical, thermal or complete-enclosure release implied.']}
    for name,shape in parts.items():
        bb=shape.BoundingBox()
        checks['solids'][name]={'valid':shape.isValid(),'solid_count':len(shape.Solids()),'volume_mm3':round(shape.Volume(),3),
                               'bounds_mm':[round(v,3) for v in [bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax]]}
        assert shape.isValid() and len(shape.Solids())==1,name
    for q in [0,3.5,8,12.3,16]:
        mask=parts['guard-slider'].translate((0,0,q))
        for label,shape in [('rear',parts['guard-fixed-rear']),('front',parts['guard-fixed-front']),('retainer',parts['c3-retainer'])]:
            vol=common_volume(mask,shape);checks['assembled_collisions'].append({'q':q,'pair':'slider/'+label,'overlap_mm3':round(vol,8)})
            assert vol<1e-6,(q,label,vol)
    fixed=[('rear',parts['guard-fixed-rear']),('front',parts['guard-fixed-front']),('retainer',parts['c3-retainer'])]
    for i,(n,a) in enumerate(fixed):
        for m,b in fixed[i+1:]:
            vol=common_volume(a,b);checks['assembled_collisions'].append({'pair':n+'/'+m,'overlap_mm3':round(vol,8)});assert vol<1e-6,(n,m,vol)
    for n,a in fixed:
        for m,b in refs.items():
            vol=common_volume(a,b);checks['assembled_collisions'].append({'pair':n+'/'+m,'overlap_mm3':round(vol,8)});assert vol<1e-6,(n,m,vol)
    p,s,d=P['port_axes'],P['slider'],P['dummy_sections']
    for q in [0,3.4,3.6,8,12.2,12.4,16]:
        mask=parts['guard-slider'].translate((0,0,q));states={}
        for name,x,z,w,h in [('J1',p['J1_x'],p['bus_z_candidate'],d['bus_width'],d['bus_height_candidate']),
                             ('J2',p['J2_x'],p['bus_z_candidate'],d['bus_width'],d['bus_height_candidate']),
                             ('USB',p['USB_x'],p['usb_z_candidate'],d['usb_width_candidate'],d['usb_height_candidate'])]:
            states[name]=common_volume(mask,aperture(x,z,w,h,-6.8,-4.2))<1e-6
        assert not (states['USB'] and (states['J1'] or states['J2'])),(q,states)
        checks['gauge_exclusion'].append({'q':q,'nominal_cross_section_admitted':states})
    r=P['retainer']
    for q in [0,7.5,8,8.5,16]:
        mask=parts['guard-slider'].translate((0,0,q))
        head=aperture(r['key_x'][0],r['key_z'],r['head_width'],r['head_height'],r['head_y_front']+2.5,r['head_y_back']+2.5)
        overlap=common_volume(mask,head)
        checks['retainer_release'].append({'q':q,'head_withdrawal_overlap_mm3':round(overlap,6),'nominal_release':overlap<1e-6})
        assert (overlap<1e-6)==(q==8),(q,overlap)
    for q in [0,8,16]:
        overlap=common_volume(parts['guard-slider'].translate((0,0,q)),parts['guard-fixed-front'].translate((0,-6,0)))
        checks['front_cover_release'].append({'q':q,'cover_withdrawal_overlap_mm3':round(overlap,6),'nominal_release':overlap<1e-6})
        assert (overlap<1e-6)==(q==8),(q,overlap)
    checks['nominal_intervals_mm']={'bus_gauge_admitted_q':[0,(s['bus_window_height']-d['bus_height_candidate'])/2],
                                    'USB_gauge_admitted_q':[s['travel']-(s['usb_window_height']-d['usb_height_candidate'])/2,s['travel']],
                                    'retainer_release_q':[s['assembly_q']-(r['release_window_height']-r['head_height'])/2,s['assembly_q']+(r['release_window_height']-r['head_height'])/2],
                                    'transverse_nominal_deadband':s['travel']-(s['bus_window_height']-d['bus_height_candidate'])/2-(s['usb_window_height']-d['usb_height_candidate'])/2}
    return checks


def export(parts,refs):
    for name,shape in parts.items():
        cq.exporters.export(shape,str(HERE/(name+'.step')))
        cq.exporters.export(shape,str(HERE/(name+'.stl')),tolerance=.08,angularTolerance=.15)
    assembly=cq.Assembly(name='Bus_Tag_Reader_Rev_B_Guard_UNQUALIFIED')
    color={'guard-fixed-rear':cq.Color(.18,.29,.36),'guard-fixed-front':cq.Color(.11,.52,.55),
           'guard-slider':cq.Color(.92,.54,.17),'c3-retainer':cq.Color(.45,.41,.70)}
    for name,shape in parts.items():assembly.add(shape,name=name.replace('-','_'),color=color[name])
    for name,shape in refs.items():assembly.add(shape,name=name,color=cq.Color(.50,.62,.54))
    assembly.save(str(HERE/'guard-assembly-bus.step'))
    for q,state in [(0,'bus'),(16,'service')]:
        shapes=[shape.translate((0,0,q)) if name=='guard-slider' else shape for name,shape in parts.items()]
        compound=cq.Compound.makeCompound(shapes+list(refs.values()))
        cq.exporters.export(compound,str(HERE/f'assembly-{state}.svg'),exportType='SVG',opt={'width':1100,'height':800,
            'projectionDir':(1,-2,1.4),'showAxes':False,'showHidden':False,'strokeWidth':.4,
            'marginLeft':25,'marginTop':25})


def check_exports(parts):
    evidence={}
    for name,shape in parts.items():
        restored=cq.importers.importStep(str(HERE/(name+'.step'))).val()
        assert restored.isValid() and len(restored.Solids())==1,name
        error=abs(restored.Volume()-shape.Volume())
        assert error<1e-4,(name,error)
        raw=(HERE/(name+'.stl')).read_bytes();count=struct.unpack_from('<I',raw,80)[0]
        assert len(raw)==84+50*count,(name,'binary STL length')
        edges=Counter();degenerate=0
        for n in range(count):
            values=struct.unpack_from('<12fH',raw,84+50*n)
            verts=[tuple(round(v,5) for v in values[i:i+3]) for i in [3,6,9]]
            if len(set(verts))<3:degenerate+=1
            for a,b in zip(verts,verts[1:]+verts[:1]):edges[tuple(sorted((a,b)))]+=1
        bad=sum(1 for uses in edges.values() if uses!=2)
        assert not bad and not degenerate,(name,bad,degenerate)
        evidence[name]={'step_reimport_valid':True,'step_volume_difference_mm3':round(error,9),
                        'stl_triangle_count':count,'stl_nonmanifold_or_boundary_edges':bad,
                        'stl_degenerate_triangles':degenerate}
    assembly=cq.importers.importStep(str(HERE/'guard-assembly-bus.step')).val()
    assert assembly.isValid(),'STEP assembly invalid'
    evidence['assembly']={'step_reimport_valid':True,'solid_count_including_placeholders':len(assembly.Solids())}
    return evidence


def main():
    parts={'guard-fixed-rear':rear_frame(),'guard-fixed-front':front_cover(),
           'guard-slider':slider(),'c3-retainer':retainer()}
    refs=references()
    checks=check(parts,refs)
    export(parts,refs)
    for view in HERE.glob('assembly-*.svg'):
        view.write_text('\n'.join(line.rstrip() for line in view.read_text().splitlines())+'\n')
    checks['exported_geometry']=check_exports(parts)
    checks['input_sha256']={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest()
                            for name in ['build_guard.py','parameters.json']}
    (HERE/'cad-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    print('Four valid single-solid parts; nominal assembly/gauge/key checks passed.')
    print('Physical contact exclusion, actual fit and manufacturing release remain unqualified.')


if __name__=='__main__': main()
