#!/usr/bin/env python3
"""Render actual CadQuery surfaces, not an illustrative/generated product image."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Patch
import build_guard as cad

HERE=Path(__file__).resolve().parent
COLORS={'guard-fixed-rear':'#365563','guard-fixed-front':'#2C9091','guard-slider':'#E5983B','c3-retainer':'#8769A5',
        'PCB_reference':'#517966','module_reference':'#8EB396','socket_references':'#3C454A',
        'USB_shell_reference':'#BAC6CC','header_references':'#454D52'}


def add_shape(ax,shape,color,alpha=1):
    verts,faces=shape.tessellate(.18,.25)
    v=[(p.x,p.y,p.z) for p in verts]
    poly=Poly3DCollection([[v[i] for i in tri] for tri in faces],facecolor=color,
                          edgecolor='none',alpha=alpha,zsort='average')
    ax.add_collection3d(poly)


def main():
    parts={'guard-fixed-rear':cad.rear_frame(),'guard-fixed-front':cad.front_cover(),
           'guard-slider':cad.slider(),'c3-retainer':cad.retainer()}
    refs=cad.references()
    fig=plt.figure(figsize=(14,10),facecolor='white')
    modes=[('BUS: q = 0 mm',0,False),('SERVICE: q = 16 mm',16,False),
           ('Exploded assembly: neutral q = 8 mm',8,True)]
    for idx,(title,q,exploded) in enumerate(modes,1):
        ax=fig.add_subplot(2,2,idx,projection='3d')
        for name,shape in parts.items():
            shift=(0,0,q) if name=='guard-slider' else (0,0,0)
            if exploded:
                if name=='guard-fixed-front':shift=(0,-42,0)
                if name=='guard-slider':shift=(0,-20,q)
                if name=='c3-retainer':shift=(0,8,18)
            add_shape(ax,shape.translate(shift),COLORS[name],.60 if name=='guard-fixed-front' and not exploded else 1)
        for name,shape in refs.items():add_shape(ax,shape,COLORS[name],.95)
        ax.set_xlim(-3,92);ax.set_ylim(-62 if exploded else -18,54);ax.set_zlim(-25,44)
        ax.set_box_aspect((95,116 if exploded else 72,69));ax.view_init(elev=27 if exploded else 23,azim=-48 if exploded else -72)
        ax.set_proj_type('ortho');ax.set_axis_off();ax.set_title(title,fontsize=15,fontweight='bold',loc='left',pad=2)
    ax=fig.add_subplot(2,2,4);ax.axis('off')
    ax.text(0,1,'EDITABLE PROTOTYPE CAD',va='top',fontsize=17,fontweight='bold',color='#1C3B48')
    paragraphs=[
        '89 x 52 mm carrier; six standard mounting holes.',
        'Front guard: 92 x 63 mm. Maximum front reach: 15 mm.',
        'Orange mask moves vertically. Either bus section traps BUS;\nUSB section traps SERVICE in the nominal gauge model.',
        'T-keys capture the purple module retainer. It releases only\nat q = 8 mm, with both connector families blocked nominally.',
        'Board/module/header shapes are reference placeholders.\nOnly the four colored guard/retainer parts are designed solids.',
        'QUALIFICATION PENDING: actual socket/cable geometry,\nfirst electrical make/last break, forces, wear and tolerance.\nThis drawing does not establish safe hardware operation.'
    ]
    y=.89
    for text in paragraphs:
        ax.text(0,y,text,va='top',fontsize=11.5,linespacing=1.5,color='#263B45');y-=.12 if '\n' not in text else .16
    fig.legend(handles=[Patch(color=COLORS[k],label=v) for k,v in [('guard-fixed-rear','Fixed rear frame'),
               ('guard-fixed-front','Fixed front cover'),('guard-slider','Captive slider'),('c3-retainer','Captured C3 retainer')]],
               loc='lower center',bbox_to_anchor=(.5,.045),ncol=4,frameon=False,fontsize=11)
    fig.suptitle('Bus Tag Reader Rev B - Guard and Module Retainer',x=.04,ha='left',fontsize=20,fontweight='bold',color='#163644',y=.99)
    fig.subplots_adjust(left=.02,right=.98,top=.88,bottom=.10,wspace=.04,hspace=.06)
    fig.savefig(HERE/'mechanical-review.png',dpi=140,bbox_inches='tight')
    print(HERE/'mechanical-review.png')

if __name__=='__main__':main()
