"""Perimeter (EdenMods): original fence and gate models, written in the game's compiled FBXPart record format
with our own meshlib (models/meshlib.py). Textures: the game's own atlas, referenced by UV at runtime
(nothing from the game is copied into the mod). Units = metres, Y up, local +X = along the fence, +Z = front.

Outputs (data/models):
  PerimeterFenceSection   2.0 m section, centred (x -1..1), 1.55 m high
  PerimeterEndPost        end post
  PerimeterCornerPost     heavier corner post
  PerimeterWalkFrame      walk gate posts + header (2.5 m wide, posts at x = +-1.25)
  PerimeterWalkLeaf       walk gate leaf, origin at the hinge, extends to +X (2.30 m)
  PerimeterDoubleFrame    vehicle double gate posts (6.4 m wide, posts at x = +-3.1)
  PerimeterDoubleLeaf     one vehicle gate leaf, origin at the hinge, extends to +X (2.94 m)
  PerimeterSlideFrame     sliding gate posts, ground track and drive box (opening x -2.5..2.5, parks to -X)
  PerimeterSlideLeaf      sliding gate leaf, centred (x -2.55..2.55)
"""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from meshlib import *
import numpy as np, struct
_mbox=box
def box(x0,x1,y0,y1,z0,z1,faces):
    """meshlib.box with sorted bounds (0.6.1: a box given max..min came out inside-out = invisible from outside)"""
    _mbox(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),min(z0,z1),max(z0,z1),faces)

DARKS=(6,15)
def tube(x0,x1,y0,y1,z0,z1,style=DARKS,region='strip',ends=True):
    skip=() if ends else ('+y','-y')
    box(x0,x1,y0,y1,z0,z1,allf(region,style,skip=skip))
def bar(a,b,w,region='strip',style=METAL):
    a=np.array(a,float); b=np.array(b,float); d=b-a; d/=np.linalg.norm(d)
    up=np.array([0,0,1.0]) if abs(d[2])<0.9 else np.array([0,1.0,0])
    u=np.cross(d,up); u/=np.linalg.norm(u); v=np.cross(d,u)
    c=[u*w+v*w,-u*w+v*w,-u*w-v*w,u*w-v*w]
    for i in range(4):
        p0=a+c[i]; p1=a+c[(i+1)%4]; p2=b+c[(i+1)%4]; p3=b+c[i]
        quad(p2,p3,p0,p1,region,style)   # 0.6.1: outward (was inward)
def baseplate(cx,cz,h,style=METAL):
    f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',style); box(cx-h,cx+h,0,0.03,cz-h,cz+h,f)
    for sx in (-1,1):
        for sz in (-1,1):
            bx=cx+sx*(h-0.035); bz=cz+sz*(h-0.035)
            box(bx-0.015,bx+0.015,0.03,0.05,bz-0.015,bz+0.015,allf('strip',METAL,skip=('-y',)))
def cap(cx,cz,h,y):
    box(cx-h,cx+h,y,y+0.05,cz-h,cz+h,allf('strip',ACCENT,skip=('-y',)))
    box(cx-h*0.6,cx+h*0.6,y+0.05,y+0.08,cz-h*0.6,cz+h*0.6,allf('strip',DARKS,skip=('-y',)))
def infill(x0,x1,y_kick0,y_kick1,y_bar0,y_bar1,step,z=0.0,bw=0.016):
    """kick plate (tread texture) + vertical bars between x0..x1"""
    box(x0,x1,y_kick0,y_kick1,z-0.012,z+0.012,{'+z':('tread3',METAL),'-z':('tread3',METAL),'+y':('strip',METAL)})
    n=max(1,int(round((x1-x0)/step)))
    for i in range(1,n):
        x=x0+(x1-x0)*i/n
        box(x-bw,x+bw,y_bar0,y_bar1,z-bw,z+bw,allf('strip',METAL,skip=('+y','-y')))
GLASS_TILE=5+8*8          # tile of the GLASS style (5,8)
def write(path):
    """meshlib.write plus a glass index list: triangles drawn in the GLASS style go to the record's glass (Gl) list,
    like the game's own "Glass" material (o.l "Glass" = q(5,0,0).a(): layer 5, tile 0, flag e -> indicesBGl), so the
    game renders them in its blended glass pass instead of as opaque blue."""
    gl=[t for t in tris if all(verts[i]['tile']==GLASS_TILE for i in t)]
    op=[t for t in tris if not all(verts[i]['tile']==GLASS_TILE for i in t)]
    for t in gl:
        for i in t: verts[i]['tile']=0; verts[i]['layer']=5
    if not op: op=[(0,0,0)]                 # the loader needs at least one opaque triangle (zero-area here)
    pos=np.array([v['pos'] for v in verts]); mn=pos.min(0); mx=pos.max(0)
    out=bytearray()
    out+=struct.pack('>b',2)
    out+=struct.pack('>4i',len(verts),len(op),len(gl),0)      # nbVertex, nbTriangles, nbTrianglesGl, nbTrianglesG
    out+=struct.pack('>3f',*mn)+struct.pack('>3f',*mx)
    out+=struct.pack('>4i',0,0,0,0)
    out+=struct.pack('>16f',*[1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1])
    for v in verts:
        out+=struct.pack('>3f',*v['pos'])
        out+=struct.pack('>I',pack_dir(v['n']))
        out+=struct.pack('>I',half_bits(v['uv'][0]) | half_bits(v['uv'][1])<<16)
        out+=struct.pack('>I',(v['tile']&0xFF) | 255<<8 | (v['layer']&0xFF)<<16 | 255<<24)
        out+=struct.pack('>I',pack_dir(v['t']))
        out+=struct.pack('>I',pack_dir(v['b']))
    for a,b,c in op: out+=struct.pack('>3h',a,b,c)          # opaque list, then G list (none), then glass list
    for a,b,c in gl: out+=struct.pack('>3h',a,b,c)
    open(path,'wb').write(out)
    return mn,mx
def save(name):
    out=os.path.join(OUT,name+'.model'); mn,mx=write(out); print(name,len(verts),'v',len(tris),'t',mn.round(2),mx.round(2)); reset()

OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'out')
os.makedirs(OUT,exist_ok=True)

# ------------------------------------------------------------------ fence section (2.0 m)
reset()
L=1.0
tube(-L,L,0.06,0.14,-0.035,0.035)                                   # bottom rail
tube(-L,L,0.74,0.80,-0.03,0.03)                                     # mid rail
box(-L,L,1.42,1.52,-0.045,0.045,allf('strip',ACCENT))               # top rail, building colour
box(-L,L,1.52,1.545,-0.03,0.03,allf('strip',DARKS,skip=('-y',)))    # top lip
infill(-L,L,0.14,0.36,0.36,1.42,0.2)
for x in (-0.6,0.0,0.6):                                            # short braces behind the kick plate
    box(x-0.02,x+0.02,0.14,0.74,-0.05,-0.012,allf('strip',DARKS,skip=('+y','-y')))
# slim stanchion at the -X end (gives a post rhythm every 2 m) + foot
tube(-L+0.01,-L+0.07,0.0,1.52,-0.03,0.03,DARKS,ends=False)
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-L-0.04,-L+0.12,0,0.025,-0.09,0.09,f)
save('PerimeterFenceSection')

# ------------------------------------------------------------------ end post
reset()
baseplate(0,0,0.16)
tube(-0.07,0.07,0.03,1.62,-0.07,0.07,DARKS,region='vpanel5',ends=False)
cap(0,0,0.09,1.62)
for y in (0.10,0.77,1.47):                                          # rail brackets on both sides
    for sx in (-1,1):
        box(min(sx*0.07,sx*0.11),max(sx*0.07,sx*0.11),y-0.04,y+0.04,-0.05,0.05,allf('strip',METAL))
box(-0.075,0.075,1.20,1.26,-0.075,0.075,allf('strip',ACCENT,skip=('+y','-y')))
save('PerimeterEndPost')

# ------------------------------------------------------------------ corner post (heavier, hazard band, brackets on 4 sides)
reset()
baseplate(0,0,0.22)
tube(-0.10,0.10,0.03,1.70,-0.10,0.10,DARKS,region='vpanel5',ends=False)
cap(0,0,0.125,1.70)
box(-0.105,0.105,1.05,1.25,-0.105,0.105,allf('strip',YELLOW,skip=('+y','-y')))
for yy in (1.09,1.17):
    box(-0.108,0.108,yy,yy+0.035,-0.108,0.108,allf('strip',DARKS,skip=('+y','-y')))
for y in (0.10,0.77,1.47):
    for sx in (-1,1):
        box(min(sx*0.10,sx*0.14),max(sx*0.10,sx*0.14),y-0.04,y+0.04,-0.05,0.05,allf('strip',METAL))
        box(-0.05,0.05,y-0.04,y+0.04,min(sx*0.10,sx*0.14),max(sx*0.10,sx*0.14),allf('strip',METAL))
save('PerimeterCornerPost')

def gate_post(cx,h,top,hinge_side=None,latch=False):
    baseplate(cx,0,h+0.09)
    tube(cx-h,cx+h,0.03,top,-h,h,DARKS,region='vpanel5',ends=False)
    cap(cx,0,h+0.02,top)
    box(cx-h-0.005,cx+h+0.005,top-0.55,top-0.42,-h-0.005,h+0.005,allf('strip',ACCENT,skip=('+y','-y')))
    if hinge_side is not None:                                      # hinge knuckles on the inner face
        s=hinge_side
        for y in (0.30,1.30 if top<2.1 else 1.60):
            x0=cx+s*h; x1=cx+s*(h+0.05)
            box(min(x0,x1),max(x0,x1),y-0.07,y+0.07,-0.035,0.035,allf('strip',METAL))
    if latch:
        s=-1 if cx>0 else 1
        x0=cx+s*h; x1=cx+s*(h+0.06)
        box(min(x0,x1),max(x0,x1),0.95,1.15,-0.06,0.06,{'+z':('btnRG',PANEL),'-z':('btnRG',PANEL),'+y':('strip',DARKS),
            ('-x' if s<0 else '+x'):('strip',DARKS)})

def leaf(x0,x1,h_top,bar_step,brace=True,z=0.0,kick=0.36,mid=0.80):
    tube(x0,x0+0.06,0.10,h_top,z-0.03,z+0.03,DARKS,ends=True)       # stiles
    tube(x1-0.06,x1,0.10,h_top,z-0.03,z+0.03,DARKS,ends=True)
    tube(x0,x1,0.10,0.17,z-0.032,z+0.032)                           # bottom rail
    tube(x0,x1,mid-0.03,mid+0.03,z-0.028,z+0.028)                   # mid rail
    box(x0,x1,h_top-0.09,h_top,z-0.042,z+0.042,allf('strip',ACCENT))# top rail, building colour
    infill(x0+0.06,x1-0.06,0.17,kick,kick,h_top-0.09,bar_step,z=z)
    if brace:
        bar((x0+0.06,0.20,z-0.03),(x1-0.06,h_top-0.12,z-0.03),0.018,'strip',DARKS)

# ------------------------------------------------------------------ walk gate
reset()
gate_post(-1.25,0.075,2.05,hinge_side=1)
gate_post( 1.25,0.075,2.05,latch=True)
box(-1.25,1.25,2.05,2.15,-0.06,0.06,allf('strip',DARKS))           # header
box(-1.17,1.17,2.08,2.12,-0.065,0.065,{'+z':('lightsSmall',DECAL),'-z':('lightsSmall',DECAL)}) if False else None
box(-0.9,0.9,2.07,2.13,-0.064,0.064,{'+z':('strip',ACCENT),'-z':('strip',ACCENT)})
save('PerimeterWalkFrame')
reset()
leaf(0.0,2.30,1.55,0.2)
box(2.18,2.26,0.93,1.08,-0.06,0.06,allf('strip',METAL))             # handle block
save('PerimeterWalkLeaf')

# ------------------------------------------------------------------ vehicle double gate
reset()
gate_post(-3.1,0.12,2.30,hinge_side=1)
gate_post( 3.1,0.12,2.30,hinge_side=-1)
box(-0.10,0.10,0,0.07,-0.10,0.10,allf('strip',YELLOW,skip=('-y',)))  # centre ground stop
save('PerimeterDoubleFrame')
reset()
leaf(0.0,2.94,1.90,0.25,brace=False)
bar((0.06,0.20,-0.032),(2.88,1.78,-0.032),0.02,'strip',DARKS)        # X brace
bar((0.06,1.78,-0.032),(2.88,0.20,-0.032),0.02,'strip',DARKS)
box(2.80,2.94,0.10,0.60,-0.05,0.05,allf('strip',YELLOW))            # yellow meeting stile (centre)
box(2.86,2.92,0.0,0.10,-0.02,0.02,allf('strip',METAL))              # drop bolt
save('PerimeterDoubleLeaf')

# ------------------------------------------------------------------ sliding gate
reset()
ZT=0.25
gate_post( 2.62,0.10,2.10,latch=True)                               # receiver post
gate_post(-2.62,0.10,2.10)                                           # guide post
for z in (ZT-0.12,ZT+0.12):                                          # guide rollers straddling the leaf top
    box(-2.70,-2.50,1.82,2.00,z-0.04,z+0.04,allf('strip',METAL))
box(-2.72,-2.48,2.00,2.05,ZT-0.18,ZT+0.18,allf('strip',DARKS))
box(-2.62,-2.52,2.00,2.05,0.05,ZT-0.16,allf('strip',DARKS))
tube(-8.05,-7.85,0.0,0.55,ZT+0.08,ZT+0.22,DARKS)                     # end stop
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL)
box(-8.05,2.72,0.0,0.04,ZT-0.09,ZT+0.09,f)                          # ground track
box(-8.05,2.72,0.04,0.065,ZT-0.012,ZT+0.012,allf('strip',METAL,skip=('-y',)))
box(-3.55,-2.95,0.0,0.62,ZT+0.16,ZT+0.52,{'+z':('wall5screen',PANEL),'-z':('strip',DARKS),'+x':('vent5',DARKS),'-x':('vent5',DARKS),'+y':('strip',ACCENT)})  # drive box
box(-3.40,-3.10,0.40,0.52,ZT+0.52,ZT+0.53,{'+z':('btnRG',DECAL)})
save('PerimeterSlideFrame')
reset()
leaf(-2.55,2.55,1.90,0.25,brace=False,kick=0.12,mid=1.05)
box(-2.49,2.49,0.17,0.45,-0.03,0.03,{'+z':('truss3',METAL),'-z':('truss3',METAL),'+y':('strip',DARKS)})  # truss beam
for x in (-1.9,1.9):                                                 # rollers
    box(x-0.09,x+0.09,0.02,0.11,-0.05,0.05,allf('strip',DARKS))
box(2.40,2.55,0.95,1.15,-0.06,0.06,allf('strip',YELLOW))
save('PerimeterSlideLeaf')

# ======================================================================== 0.2.0 fence types
# All sections: 2.0 m along X, centred, a slim stanchion / joint at the -X end; posts at x = 0.
# Concrete uses the game's own grey mottled atlas tile (layer 3) tinted with the game's grey palette entries.
R['concrete3']=(3,400,1500,1290,1850)
CONC=(5,13); CONC_L=(5,0); WIRE=(6,14); TPOST=(6,3)
def concrete(x0,x1,y0,y1,z0,z1,style=CONC,skip=()):
    box(x0,x1,y0,y1,z0,z1,allf('concrete3',style,skip=skip))
def wire_h(x0,x1,y,z=0.0,w=0.005):
    box(x0,x1,y-w,y+w,z-w,z+w,{'+z':('strip',WIRE),'-z':('strip',WIRE),'+y':('strip',WIRE),'-y':('strip',WIRE)})
def wire_v(x,y0,y1,z=0.0,w=0.005):
    box(x-w,x+w,y0,y1,z-w,z+w,{'+z':('strip',WIRE),'-z':('strip',WIRE),'+x':('strip',WIRE),'-x':('strip',WIRE)})
def mesh_panel(x0,x1,y0,y1,z=0.0,dx=0.1,dy=0.2):
    """welded wire mesh: verticals every dx, horizontals every dy"""
    n=int(round((x1-x0)/dx))
    for i in range(1,n): wire_v(x0+(x1-x0)*i/n,y0,y1,z)
    m=int(round((y1-y0)/dy))
    for j in range(0,m+1): wire_h(x0,x1,y0+(y1-y0)*j/m,z)
def stanchion(top,h=0.03,style=DARKS):
    tube(-1.0+0.01,-1.0+0.01+2*h,0.0,top,-h,h,style,ends=False)
    f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-1.04,-0.88,0,0.025,-0.09,0.09,f)
def sq_post(h,top,plate=0.16,style=DARKS,capc=True):
    baseplate(0,0,plate)
    tube(-h,h,0.03,top,-h,h,style,region='vpanel5',ends=False)
    if capc: cap(0,0,h+0.02,top)
def barbs(x0,x1,y,z=0.0,step=0.25,s=0.035):
    x=x0+step/2
    while x<x1:
        bar((x-s,y-s,z),(x+s,y+s,z),0.004,'strip',WIRE); bar((x-s,y+s,z),(x+s,y-s,z),0.004,'strip',WIRE)
        x+=step
def coil(x0,x1,yc,zc,r=0.30,pitch=0.14,seg=10,w=0.007):
    """concertina razor coil along X: a helix of flat tape with small blade tabs"""
    import math
    turns=int((x1-x0)/pitch); N=turns*seg
    prev=None
    for i in range(N+1):
        t=i/seg; a=2*math.pi*t; x=x0+(x1-x0)*i/N
        p=(x+0.02*math.sin(3*a), yc+r*math.sin(a), zc+r*math.cos(a))
        if prev is not None: bar(prev,p,w,'strip',WIRE)
        if i%4==0:                                                   # blade tab
            bar((p[0]-0.02,p[1],p[2]),(p[0]+0.02,p[1],p[2]),0.008,'strip',METAL)
        prev=p

# ------------------------------------------------------------------ tall fence (3 m welded mesh)
reset()
L=1.0
stanchion(3.0,0.035)
tube(-L,L,0.05,0.13,-0.03,0.03)                                     # bottom rail
tube(-L,L,1.46,1.52,-0.025,0.025)                                   # mid rail
box(-L,L,2.90,3.00,-0.04,0.04,allf('strip',ACCENT))                 # top rail, building colour
mesh_panel(-0.93,L,0.13,2.90,z=0.03)
save('PerimeterTallSection')
reset()
sq_post(0.08,3.10,0.18)
for y in (0.09,1.49,2.95):
    for sx in (-1,1):
        box(min(sx*0.08,sx*0.12),max(sx*0.08,sx*0.12),y-0.04,y+0.04,-0.05,0.05,allf('strip',METAL))
box(-0.085,0.085,2.40,2.50,-0.085,0.085,allf('strip',ACCENT,skip=('+y','-y')))
save('PerimeterTallPost')

# ------------------------------------------------------------------ concrete wall (2.4 m precast panels)
reset()
concrete(-0.985,0.985,0.0,2.30,-0.10,0.10,skip=('-y',))            # panel
concrete(-1.0,1.0,2.30,2.42,-0.13,0.13,CONC_L,skip=('-y',))          # coping
concrete(-1.0,1.0,0.0,0.18,-0.14,0.14,CONC_L,skip=('-y',))           # footing strip
box(-1.0,-0.985,0.18,2.30,-0.07,0.07,allf('strip',DARKS,skip=('+y','-y')))   # panel joint
for y in (0.75,1.55):                                                # form-tie lines (subtle)
    box(-0.985,0.985,y-0.006,y+0.006,-0.102,0.102,{'+z':('strip',CONC_L),'-z':('strip',CONC_L)})
save('PerimeterWallSection')
reset()
concrete(-0.20,0.20,0.0,2.55,-0.20,0.20,skip=('-y',))
concrete(-0.24,0.24,2.55,2.67,-0.24,0.24,CONC_L,skip=('-y',))
concrete(-0.15,0.15,2.67,2.72,-0.15,0.15,CONC_L,skip=('-y',))
concrete(-0.24,0.24,0.0,0.18,-0.24,0.24,CONC_L,skip=('-y',))
save('PerimeterWallPost')

# ------------------------------------------------------------------ concrete base fence (0.6 m plinth + steel bars)
reset()
concrete(-1.0,1.0,0.0,0.55,-0.12,0.12,skip=('-y',))
concrete(-1.0,1.0,0.55,0.62,-0.14,0.14,CONC_L,skip=('-y',))
tube(-L,L,0.62,0.68,-0.03,0.03)                                     # bottom rail on the plinth
box(-L,L,1.82,1.92,-0.045,0.045,allf('strip',ACCENT))               # top rail, building colour
tube(-L+0.01,-L+0.07,0.62,1.92,-0.03,0.03,DARKS,ends=False)          # stanchion
n=16
for i in range(1,n):                                                 # bars with spear tips
    x=-L+2*L*i/n
    box(x-0.014,x+0.014,0.68,1.82,-0.014,0.014,allf('strip',METAL,skip=('+y','-y')))
    bar((x,1.92,0),(x,2.00,0),0.012,'strip',DARKS)
save('PerimeterPlinthSection')
reset()
concrete(-0.20,0.20,0.0,0.62,-0.20,0.20,skip=('-y',))
concrete(-0.23,0.23,0.62,0.68,-0.23,0.23,CONC_L,skip=('-y',))
tube(-0.075,0.075,0.68,2.02,-0.075,0.075,DARKS,region='vpanel5',ends=False)
cap(0,0,0.095,2.02)
box(-0.08,0.08,1.55,1.62,-0.08,0.08,allf('strip',ACCENT,skip=('+y','-y')))
save('PerimeterPlinthPost')

# ------------------------------------------------------------------ barbed wire fence (T-post + 4 barbed strands)
reset()
tube(-0.985,-0.955,0.0,1.50,-0.02,0.02,TPOST,ends=False)             # T-post
box(-0.99,-0.95,0.0,1.50,-0.005,0.03,allf('strip',TPOST,skip=('+y','-y')))
box(-0.99,-0.95,1.50,1.52,-0.025,0.03,allf('strip',DARKS,skip=('-y',)))
for y in (0.30,0.65,1.00,1.38):
    wire_h(-L,L,y,z=0.035,w=0.004)
    barbs(-L,L,y,z=0.035)
save('PerimeterBarbedSection')
reset()
tube(-0.06,0.06,0.0,1.60,-0.06,0.06,TPOST,region='vpanel5',ends=False)   # heavy strainer post
cap(0,0,0.075,1.60)
bar((0.06,0.05,0),(0.55,0.0,0),0.03,'strip',TPOST) if False else None
for y in (0.30,0.65,1.00,1.38):
    box(-0.075,0.075,y-0.025,y+0.025,-0.075,0.075,allf('strip',METAL,skip=('+y','-y')))
save('PerimeterBarbedPost')

# ------------------------------------------------------------------ razor wire fence (2.2 m mesh + concertina coil on top)
reset()
stanchion(2.25,0.035)
tube(-L,L,0.05,0.13,-0.03,0.03)
box(-L,L,2.15,2.25,-0.04,0.04,allf('strip',ACCENT))
mesh_panel(-0.93,L,0.13,2.15,z=0.03,dx=0.1,dy=0.15)
for x in (-0.95,):                                                   # Y-arm brackets at the stanchion
    bar((x,2.25,0),(x,2.62,-0.22),0.018,'strip',DARKS)
    bar((x,2.25,0),(x,2.62,0.22),0.018,'strip',DARKS)
for z in (-0.20,0.20):
    wire_h(-L,L,2.60,z=z,w=0.004); barbs(-L,L,2.60,z=z,step=0.3)
coil(-L,L,2.62,0.0,r=0.27)
save('PerimeterRazorSection')
reset()
sq_post(0.08,2.30,0.18)
bar((0,2.30,0),(0,2.68,-0.25),0.025,'strip',DARKS); bar((0,2.30,0),(0,2.68,0.25),0.025,'strip',DARKS)
box(-0.085,0.085,1.80,1.88,-0.085,0.085,allf('strip',YELLOW,skip=('+y','-y')))
save('PerimeterRazorPost')

# ------------------------------------------------------------------ low rail fence (1 m, paths and edges)
reset()
tube(-0.99,-0.94,0.0,1.00,-0.025,0.025,DARKS,ends=False)
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-1.03,-0.90,0,0.02,-0.07,0.07,f)
box(-L,L,0.92,1.00,-0.035,0.035,allf('strip',ACCENT))
tube(-L,L,0.48,0.54,-0.025,0.025)
save('PerimeterRailSection')
reset()
sq_post(0.055,1.08,0.12)
box(-0.06,0.06,0.70,0.78,-0.06,0.06,allf('strip',YELLOW,skip=('+y','-y')))
save('PerimeterRailPost')

# ======================================================================== 0.3.0 checkpoint pack
import math
RED=(5,1); WHITE=(5,0); ORANGE=(5,9); BLACK=(6,15); GREEN=(5,3); AMBER=(5,10); GLASS=(5,8); TAN=(5,11); OLIVE=(5,4); GREY=(5,12); DGREY=(6,14)
R['plain1']=R.get('plain1',(1,720,456,1040,632))
def prism(cx,cz,r0,r1,y0,y1,style,n=8,region='strip',top=True,bottom=False,rot=0.0):
    for i in range(n):
        a0=rot+2*math.pi*i/n; a1=rot+2*math.pi*(i+1)/n
        p0=(cx+r0*math.cos(a0),y0,cz-r0*math.sin(a0)); p1=(cx+r0*math.cos(a1),y0,cz-r0*math.sin(a1))
        p2=(cx+r1*math.cos(a1),y1,cz-r1*math.sin(a1)); p3=(cx+r1*math.cos(a0),y1,cz-r1*math.sin(a0))
        quad(p0,p1,p2,p3,region,style)
        if top and r1>0.001: quad((cx,y1,cz),(cx+0.0001,y1,cz),p2,p3,region,style) if False else quad(p3,p2,(cx,y1,cz),(cx-1e-4*math.cos(a0),y1,cz+1e-4*math.sin(a0)),region,style)
        if bottom and r0>0.001: quad(p1,p0,(cx-1e-4*math.cos(a0),y0,cz+1e-4*math.sin(a0)),(cx,y0,cz),region,style)
def stripes_x(x0,x1,y0,y1,z0,z1,seg,c1,c2,region='strip'):
    n=max(1,int(round((x1-x0)/seg)))
    for i in range(n):
        a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n
        f=allf(region,c1 if i%2==0 else c2,skip=(() if i in (0,n-1) else ('+x','-x')))
        box(a,b,y0,y1,z0,z1,f)
def stripes_y(x0,x1,y0,y1,z0,z1,seg,c1,c2,region='strip'):
    n=max(1,int(round((y1-y0)/seg)))
    for i in range(n):
        a=y0+(y1-y0)*i/n; b=y0+(y1-y0)*(i+1)/n
        box(x0,x1,a,b,z0,z1,allf(region,c1 if i%2==0 else c2,skip=(() if i in (0,n-1) else ('+y','-y'))))
def cab(x0,x1,y1,z0,z1,body=PANEL,topc=BLACK):
    box(x0,x1,0,y1-0.05,z0,z1,allf('wall5',body,skip=('-y',)))
    box(x0-0.01,x1+0.01,y1-0.05,y1,z0-0.01,z1+0.01,allf('strip',topc,skip=('-y',)))

# ------------------------------------------------------------------ flap ticket gate
reset()
for sx in (-1,1):
    cx=sx*0.62
    cab(cx-0.1,cx+0.1,1.0,-0.7,0.7)
    box(cx-0.06,cx+0.06,1.0,1.03,0.45,0.62,allf('btnRG',DECAL,skip=('-y',)))           # card / ticket reader
    box(cx-0.101,cx+0.101,0.85,0.95,-0.7,-0.5,{'-z':('btnRG',DECAL)})                  # direction lights
    box(cx-0.101,cx+0.101,0.85,0.95,0.5,0.7,{'+z':('btnRG',DECAL)})
save('CpFlapCabinets')
reset()
box(0,0.5,0.45,0.95,-0.012,0.012,allf('plain1',GLASS)); box(0.44,0.5,0.45,0.95,-0.014,0.014,allf('strip',RED))
save('CpFlap')

# ------------------------------------------------------------------ paddle ticket gate (tall glass paddles)
reset()
for sx in (-1,1):
    cx=sx*0.65
    cab(cx-0.08,cx+0.08,1.05,-0.6,0.6,body=GREY)
    box(cx-0.05,cx+0.05,1.05,1.08,0.35,0.5,allf('btnRG',DECAL,skip=('-y',)))
save('CpPaddleCabinets')
reset()
box(0,0.55,0.3,1.6,-0.01,0.01,allf('plain1',GLASS)); box(0,0.04,0.3,1.6,-0.02,0.02,allf('strip',DGREY))
save('CpPaddle')

# ------------------------------------------------------------------ tripod turnstile
reset()
cab(-0.75,-0.45,1.0,-0.45,0.45,body=GREY)
box(-0.45,-0.36,0.84,1.0,-0.07,0.07,allf('strip',DGREY))                              # hub housing
box(-0.7,-0.5,1.0,1.02,-0.3,-0.1,allf('btnRG',DECAL,skip=('-y',)))
for z in (-0.4,0.4): tube(0.52,0.58,0,1.0,z-0.03,z+0.03,DARKS,ends=True)              # guide rail posts
tube(0.52,0.58,0.95,1.0,-0.4,0.4)
save('CpTripodBody')
reset()
prism(0,0,0.06,0.06,-0.06,0.06,METAL)
# 0.4.0: arms on a 45 degree cone around the hub axis (local +Y). The descriptor tilts the hub by AngleZ -135, which turns the
# arm at 180 degrees into a horizontal bar across the lane and the other two into arms angled down (classic tripod look).
PH=math.radians(45)
for th in (60,180,300):
    a=math.radians(th)
    bar((0,0,0),(0.85*math.sin(PH)*math.cos(a),0.85*math.cos(PH),-0.85*math.sin(PH)*math.sin(a)),0.022,'strip',METAL)
save('CpTripodArms')

# ------------------------------------------------------------------ full-height turnstile
reset()
for sx in (-1,1):
    x=sx*0.9
    for z in (-0.75,0.0,0.75): tube(x-0.03,x+0.03,0,2.3,z-0.03,z+0.03,DARKS,ends=False)
    for j in range(14):
        y=0.15+j*0.15
        bar((x,y,-0.75),(x,y,0.75),0.012,'strip',METAL)
        for z in (-0.5,-0.25,0.25,0.5): bar((x,y,z),(x-sx*0.12,y,z),0.01,'strip',METAL)
box(-1.0,1.0,2.3,2.42,-0.85,0.85,allf('wall5',PANEL)); box(-1.0,1.0,2.36,2.4,-0.86,0.86,allf('strip',ACCENT,skip=('+y','-y')))
save('CpFullFrame')
reset()
tube(-0.04,0.04,0,2.3,-0.04,0.04,DARKS,ends=False)
for k in range(3):
    a=2*math.pi*k/3+math.pi/6
    for j in range(14):
        y=0.15+j*0.15
        bar((0.05*math.cos(a),y,-0.05*math.sin(a)),(0.72*math.cos(a),y,-0.72*math.sin(a)),0.013,'strip',METAL)
save('CpFullRotor')

# ------------------------------------------------------------------ walk-through metal detector
reset()
for sx in (-1,1):
    box(sx*0.6-0.08,sx*0.6+0.08,0,2.2,-0.3,0.3,allf('wall5',PANEL,skip=('-y',)))
    box(sx*0.6-0.081,sx*0.6+0.081,0.2,2.0,-0.2,0.2,{'+x':('vpanel5',GREY),'-x':('vpanel5',GREY)})
box(-0.68,0.68,2.2,2.45,-0.3,0.3,allf('wall5',PANEL))
box(-0.3,0.3,2.25,2.4,0.3,0.31,{'+z':('slots',DECAL)})
box(0.32,0.42,2.3,2.38,0.3,0.32,allf('strip',GREEN))                                   # ready lamp
save('CpDetectorArch')
reset()
box(-0.12,0.12,0,0.08,-0.12,0.12,allf('strip',RED)); box(-0.08,0.08,0.08,0.12,-0.08,0.08,allf('strip',RED,skip=('-y',)))
save('CpDetectorLamp')

# ------------------------------------------------------------------ boom barrier
reset()
box(-0.55,-0.15,0,0.95,-0.25,0.25,allf('wall5',AMBER,skip=('-y',)))
stripes_y(-0.56,-0.14,0.1,0.5,-0.251,0.251,0.1,BLACK,AMBER)
box(-0.55,-0.15,0.95,1.0,-0.26,0.26,allf('strip',BLACK))
box(-0.15,-0.08,0.82,1.02,-0.08,0.08,allf('strip',DGREY))                              # pivot
tube(5.16,5.24,0,0.82,-0.04,0.04,DARKS,ends=False)                                     # rest post + fork
for z in (-0.06,0.06): box(5.14,5.26,0.82,0.95,z-0.015,z+0.015,allf('strip',AMBER))
baseplate(5.2,0,0.1)
save('CpBoomHousing')
reset()
stripes_x(0,5.1,-0.045,0.045,-0.04,0.04,0.5,RED,WHITE)
box(-0.06,0.02,-0.07,0.07,-0.07,0.07,allf('strip',DGREY))
save('CpBoomArm')

# ------------------------------------------------------------------ swing barrier (pipe arm)
reset()
tube(-0.07,0.07,0,1.2,-0.07,0.07,DARKS,region='vpanel5',ends=False); cap(0,0,0.09,1.2); baseplate(0,0,0.16)
tube(3.95,4.05,0,1.0,-0.05,0.05,DARKS,ends=False); cap(4.0,0,0.07,1.0); baseplate(4.0,0,0.12)
box(3.9,3.95,0.75,0.9,-0.04,0.04,allf('strip',AMBER))
save('CpSwingPost')
reset()
stripes_x(0,3.85,0.1,0.18,-0.035,0.035,0.55,RED,WHITE)
tube(0,3.85,-0.42,-0.36,-0.03,0.03)
for i in range(4):
    x0=i*3.85/4; x1=(i+1)*3.85/4
    bar((x0,-0.36,0),(x1,0.1,0),0.015,'strip',DARKS)
tube(3.8,3.86,-0.42,0.18,-0.03,0.03)
save('CpSwingArm')

# ------------------------------------------------------------------ crash beam
reset()
for sx in (-1,1):
    x=sx*2.4
    box(x-0.2,x+0.2,0,3.0,-0.2,0.2,allf('wall5',DGREY,skip=('-y',)))
    stripes_y(x-0.201,x+0.201,0.3,1.3,-0.201,0.201,0.2,AMBER,BLACK)
    box(x-0.22,x+0.22,3.0,3.08,-0.22,0.22,allf('strip',BLACK,skip=('-y',)))
    box(x-sx*0.2-0.02,x-sx*0.2+0.02,0.5,2.95,-0.08,0.08,allf('strip',METAL))           # guide rail
box(-2.7,-2.1,3.08,3.5,-0.25,0.25,{'+z':('vent5',DARKS),'-z':('vent5',DARKS),'+y':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY)})
save('CpCrashFrame')
reset()
stripes_x(-2.2,2.2,0.55,0.95,-0.15,0.15,0.4,AMBER,BLACK)
save('CpCrashBeam')

# ------------------------------------------------------------------ rising bollards
reset()
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-1.6,1.6,0,0.02,-0.25,0.25,f)
for x in (-1.2,0.0,1.2): prism(x,0,0.15,0.15,0.0,0.025,METAL,top=False)
box(-1.98,-1.82,0,1.0,-0.08,0.08,allf('wall5',GREY,skip=('-y',))); box(-1.97,-1.83,0.8,0.92,0.08,0.081,{'+z':('btnRG',DECAL)})
save('CpBollardBase')
reset()
prism(0,0,0.11,0.11,0,0.8,METAL,region='vpanel5',top=False)
prism(0,0,0.112,0.112,0.62,0.72,AMBER,top=False)
prism(0,0,0.11,0.1,0.8,0.9,DARKS)
save('CpBollard')

# ------------------------------------------------------------------ road blocker (wedge)
reset()
box(-1.75,1.75,0,0.04,-0.9,0.9,{'+y':('strip',DARKS)})
box(-1.7,1.7,0.04,0.045,-0.9,0.8,{'+y':('tread3',AMBER)})                             # the lowered plate (flush)
for sx in (-1,1): box(sx*1.75-0.05,sx*1.75+0.05,0,0.06,-0.9,0.9,allf('strip',BLACK,skip=('-y',)))
save('CpBlockerBase')
reset()
box(-1.7,1.7,0,0.05,0,1.7,{'+y':('tread3',AMBER),'-y':('strip',DARKS),'+x':('strip',DARKS),'-x':('strip',DARKS)})
for i in range(7):
    x=-1.5+i*0.5
    box(x-0.1,x+0.1,0.05,0.055,0.2,1.6,{'+y':('strip',BLACK)})
box(-1.7,1.7,-1.0,0.05,1.65,1.7,{'+z':('strip',AMBER),'-z':('strip',DARKS)})
stripes_x(-1.7,1.7,-0.4,0.0,1.7,1.705,0.34,BLACK,AMBER)
save('CpBlockerPlate')

# ------------------------------------------------------------------ spike strip (reel + strip that rolls out to +X)
reset()
box(-0.35,0.05,0,0.3,-0.3,0.3,allf('wall5',DGREY,skip=('-y',))); prism(-0.15,0,0.2,0.2,0.3,0.32,BLACK)
save('CpSpikeReel')
reset()
for i in range(12):
    x0=-2.35+i*0.2
    box(x0,x0+0.18,0.0,0.03,-0.2,0.2,allf('strip',DGREY if i%2 else BLACK,skip=('-y',)))
    for z in (-0.12,0.0,0.12): bar((x0+0.09,0.03,z),(x0+0.09,0.1,z),0.008,'strip',METAL)
save('CpSpikeStrip')

# ------------------------------------------------------------------ traffic light (2 aspect)
reset()
tube(-0.05,0.05,0,2.4,-0.05,0.05,DARKS,ends=False); baseplate(0,0,0.14)
box(-0.17,0.17,2.4,3.3,-0.12,0.12,allf('strip',BLACK))
for y in (3.08,2.62):
    box(-0.12,0.12,y-0.12,y+0.12,0.12,0.125,{'+z':('strip',DGREY)})                    # dark lenses
    box(-0.15,0.15,y+0.12,y+0.15,0.12,0.25,allf('strip',BLACK))                        # visor
save('CpTrafficLight')
reset(); box(-0.11,0.11,-0.11,0.11,0,0.02,allf('strip',GREEN)); save('CpLensGreen')
reset(); box(-0.11,0.11,-0.11,0.11,0,0.02,allf('strip',RED)); save('CpLensRed')

# ------------------------------------------------------------------ street lamp, bollard lamp, floodlight mast
reset()
prism(0,0,0.09,0.06,0,6.0,DARKS,region='vpanel5'); baseplate(0,0,0.18)
bar((0,5.9,0),(1.3,6.05,0),0.04,'strip',DARKS)
box(1.0,1.6,5.95,6.12,-0.16,0.16,allf('strip',DGREY))
save('CpStreetLamp')
reset(); box(1.05,1.55,0,0.02,-0.12,0.12,allf('plain1',WHITE)); save('CpLampGlow')
reset()
prism(0,0,0.1,0.1,0,0.85,DGREY,region='vpanel5'); prism(0,0,0.11,0.11,0.85,0.98,BLACK)
save('CpBollardLamp')
reset(); prism(0,0,0.105,0.105,0,0.08,WHITE,top=False); save('CpBollardGlow')
reset()
tube(-0.1,0.1,0,6.0,-0.1,0.1,DARKS,region='vpanel5',ends=False); baseplate(0,0,0.25)
box(-0.7,0.7,6.0,6.08,-0.08,0.08,allf('strip',DARKS))
for x in (-0.45,0.45):
    box(x-0.22,x+0.22,6.08,6.5,-0.1,0.25,allf('strip',DGREY))
save('CpFloodMast')
reset()
for x in (-0.45,0.45): box(x-0.19,x+0.19,6.12,6.46,0.25,0.26,{'+z':('plain1',WHITE)})
save('CpFloodGlow')

# ------------------------------------------------------------------ CCTV camera on a pole
reset()
tube(-0.05,0.05,0,3.1,-0.05,0.05,DARKS,ends=False); baseplate(0,0,0.13)
box(-0.06,0.06,3.1,3.2,-0.06,0.06,allf('strip',DGREY))
save('CpCameraPole')
reset()
box(-0.08,0.08,0,0.12,0.0,0.45,allf('wall5',WHITE)); box(-0.1,0.1,0.12,0.14,-0.02,0.5,allf('strip',WHITE))
box(-0.05,0.05,0.02,0.1,0.45,0.46,{'+z':('strip',BLACK)})
box(-0.03,0.03,-0.1,0.0,0.05,0.11,allf('strip',DGREY))
save('CpCameraHead')
reset(); box(0.04,0.065,0.08,0.105,0.455,0.47,allf('strip',RED)); save('CpCameraLed')

# ------------------------------------------------------------------ rotating warning beacon
reset()
tube(-0.04,0.04,0,2.2,-0.04,0.04,DARKS,ends=False); baseplate(0,0,0.12)
prism(0,0,0.12,0.12,2.2,2.28,BLACK)
prism(0,0,0.1,0.09,2.28,2.5,AMBER,region='plain1')
save('CpBeacon')
reset(); box(-0.02,0.02,2.3,2.46,-0.08,0.08,allf('strip',WHITE)); box(0.02,0.06,2.32,2.44,-0.06,0.06,allf('strip',METAL)); save('CpBeaconMirror')
reset(); prism(0,0,0.101,0.091,2.29,2.49,ORANGE,region='plain1',top=False); save('CpBeaconGlow')

# ------------------------------------------------------------------ control panel pedestal / card reader stand
reset()
tube(-0.06,0.06,0,1.0,-0.06,0.06,DARKS,ends=False); baseplate(0,0,0.15)
box(-0.2,0.2,1.0,1.3,-0.12,0.12,allf('wall5',GREY))
box(-0.15,0.15,1.08,1.25,0.12,0.125,{'+z':('keypad',DECAL)})
box(-0.05,0.05,1.3,1.33,-0.05,0.05,allf('strip',RED,skip=('-y',)))
save('CpPanel')
reset()
tube(-0.04,0.04,0,1.05,-0.04,0.04,DARKS,ends=False); baseplate(0,0,0.11)
box(-0.09,0.09,1.0,1.25,-0.05,0.05,allf('strip',BLACK))
box(-0.07,0.07,1.05,1.22,0.05,0.055,{'+z':('btnRG',DECAL)})
save('CpCardReader')

# ------------------------------------------------------------------ static: sawhorse, roadblock, hedgehog, cone, booth, height bar, container, queue post, planter, flagpole
reset()
for sx in (-1,1):
    x=sx*0.7
    bar((x,0,-0.3),(x,1.0,0),0.025,'strip',DARKS); bar((x,0,0.3),(x,1.0,0),0.025,'strip',DARKS)
stripes_x(-0.8,0.8,0.75,1.0,0.02,0.05,0.2,ORANGE,WHITE)
stripes_x(-0.8,0.8,0.35,0.5,0.02,0.05,0.2,WHITE,ORANGE)
save('CpSawhorse')
reset()
concrete(-1.0,1.0,0,0.6,-0.3,0.3,skip=('-y',))
for x in (-0.8,0.8): tube(x-0.03,x+0.03,0.6,1.2,-0.03,0.03,DARKS,ends=False)
stripes_x(-1.0,1.0,0.9,1.15,0.03,0.06,0.25,RED,WHITE)
for x in (-0.8,0.8): prism(x,0,0.07,0.07,1.2,1.32,AMBER,region='plain1')
save('CpRoadblock')
reset()
for d in ((1,0.7,0),(-0.5,0.7,0.87),(-0.5,0.7,-0.87)):
    d=np.array(d); d=d/np.linalg.norm(d); c=np.array([0,0.53,0])
    bar(c-d*0.9,c+d*0.9,0.05,'strip',DARKS)
    bar(c-d*0.9+np.array([0,0,0.0]),c+d*0.9,0.02,'strip',METAL)
save('CpHedgehog')
reset()
box(-0.2,0.2,0,0.04,-0.2,0.2,allf('strip',BLACK,skip=('-y',)))
prism(0,0,0.15,0.11,0.04,0.25,ORANGE,top=False); prism(0,0,0.11,0.08,0.25,0.4,WHITE,top=False)
prism(0,0,0.08,0.05,0.4,0.55,ORANGE,top=False); prism(0,0,0.05,0.035,0.55,0.62,WHITE,top=False); prism(0,0,0.035,0.02,0.62,0.72,ORANGE)
save('CpCone')
reset()
concrete(-1.2,1.2,0,0.1,-1.1,1.1,CONC_L,skip=('-y',))
W=0.04
box(-1.1,1.1,0.1,1.0,-1.0-W,-1.0+W,allf('wall5',PANEL))                                 # back wall low + glass band + top
box(-1.1,1.1,1.0,2.0,-1.0-0.01,-1.0+0.01,allf('plain1',GLASS))
box(-1.1,1.1,2.0,2.6,-1.0-W,-1.0+W,allf('wall5',PANEL))
for sx in (-1,1):
    x=sx*1.1
    box(x-W,x+W,0.1,1.0,-1.0,1.0,allf('wall5',PANEL)); box(x-0.01,x+0.01,1.0,2.0,-1.0,1.0,allf('plain1',GLASS)); box(x-W,x+W,2.0,2.6,-1.0,1.0,allf('wall5',PANEL))
box(-1.1,-0.1,0.1,1.0,1.0-W,1.0+W,allf('wall5',PANEL)); box(-1.1,-0.1,1.0,2.0,0.99,1.01,allf('plain1',GLASS)); box(-1.1,1.1,2.0,2.6,1.0-W,1.0+W,allf('wall5',PANEL))
box(-0.12,-0.08,0.1,2.0,0.96,1.04,allf('strip',DARKS)); box(1.04,1.1,0.1,2.0,0.96,1.04,allf('strip',DARKS))
box(-1.3,1.3,2.6,2.75,-1.2,1.2,allf('wall5',DGREY)); box(-1.3,1.3,2.7,2.74,-1.21,1.21,allf('strip',ACCENT,skip=('+y','-y')))
box(-1.05,1.05,0.75,0.8,-0.98,-0.55,allf('strip',DGREY))                                  # counter + monitor
box(-0.3,0.2,0.8,1.15,-0.9,-0.85,{'+z':('wall5screen',PANEL),'-z':('strip',BLACK),'+y':('strip',BLACK)})
save('CpBooth')
reset()
for sx in (-1,1):
    x=sx*3.2
    stripes_y(x-0.1,x+0.1,0,4.4,-0.1,0.1,0.4,RED,WHITE); baseplate(x,0,0.2)
stripes_x(-3.3,3.3,4.4,4.6,-0.08,0.08,0.5,AMBER,BLACK)
for x in (-2,0,2):                                                                         # hanging chains / flaps
    box(x-0.01,x+0.01,4.0,4.4,-0.01,0.01,allf('strip',METAL)); box(x-0.15,x+0.15,3.85,4.0,-0.01,0.01,allf('strip',AMBER))
save('CpHeightBar')
reset()
box(-3.05,3.05,0,2.59,-1.22,1.22,allf('wall5',OLIVE,skip=('-y',)))
for i in range(15):
    x=-2.8+i*0.4
    box(x-0.06,x+0.06,0.1,2.5,1.22,1.24,allf('strip',OLIVE,skip=('-y','+y'))); box(x-0.06,x+0.06,0.1,2.5,-1.24,-1.22,allf('strip',OLIVE,skip=('-y','+y')))
for sx in (-1,1):
    for sz in (-1,1): box(sx*3.05-0.08,sx*3.05+0.08,0,2.59,sz*1.22-0.08,sz*1.22+0.08,allf('strip',DGREY))
    box(sx*3.05-0.01,sx*3.05+0.01,0.2,2.4,-1.0,1.0,allf('vpanel5',OLIVE))
save('CpContainer')
reset()
for x in (-1.0,1.0):
    box(x-0.17,x+0.17,0,0.04,-0.17,0.17,allf('strip',DGREY,skip=('-y',))); prism(x,0,0.03,0.03,0.04,0.95,METAL,top=False); prism(x,0,0.04,0.04,0.95,1.0,DGREY)
box(-0.97,0.97,0.86,0.92,-0.004,0.004,allf('strip',ACCENT))
save('CpQueuePost')
reset()
concrete(-0.9,0.9,0,0.7,-0.45,0.45,skip=('-y',)); concrete(-0.95,0.95,0.7,0.78,-0.5,0.5,CONC_L,skip=('-y',))
box(-0.82,0.82,0.7,0.76,-0.37,0.37,{'+y':('concrete3',(5,4))})
for x in (-0.5,0.0,0.5): prism(x,0,0.18,0.0,0.76,1.2,(5,3),n=6)
save('CpPlanter')
reset()
prism(0,0,0.06,0.035,0,8.0,METAL,region='vpanel5'); baseplate(0,0,0.2); prism(0,0,0.06,0.06,8.0,8.1,AMBER)
save('CpFlagpole')
reset()
box(0.04,1.64,0,1.0,-0.005,0.005,allf('strip',ACCENT)); box(0.04,1.64,0.33,0.66,-0.006,0.006,allf('strip',WHITE))
save('CpFlag')

# ------------------------------------------------------------------ run-placed: jersey, water barrier, sandbags, hesco, speed bump
def profile_x(prof,x0,x1,style,region='concrete3'):
    """extrude a closed (z, y) profile (counter-clockwise seen from +X) along X, with end caps"""
    n=len(prof)
    for i in range(n):
        (z0,y0),(z1,y1)=prof[i],prof[(i+1)%n]
        quad((x0,y0,z0),(x0,y1,z1),(x1,y1,z1),(x1,y0,z0),region,style)
    c=np.mean(prof,axis=0)
    for i in range(n):
        (z0,y0),(z1,y1)=prof[i],prof[(i+1)%n]
        quad((x1,y0,z0),(x1,y1,z1),(x1,c[1],c[0]),(x1,c[1]+1e-5,c[0]),region,style)
        quad((x0,y1,z1),(x0,y0,z0),(x0,c[1],c[0]),(x0,c[1]+1e-5,c[0]),region,style)
reset()
J=[(0.3,0),(0.3,0.08),(0.2,0.25),(0.1,0.81),(-0.1,0.81),(-0.2,0.25),(-0.3,0.08),(-0.3,0)]
profile_x(J[::-1],-0.99,0.99,CONC)
save('CpJerseySection')
reset()
for x0,x1,cl in ((-0.99,0,RED),(0,0.99,WHITE)):
    box(x0,x1,0,0.9,-0.25,0.25,allf('wall5',cl,skip=('-y',)))
    box(x0+0.05,x1-0.05,0.9,1.0,-0.15,0.15,allf('wall5',cl,skip=('-y',)))
    box(x0+0.1,x1-0.1,0.3,0.7,-0.26,0.26,{'+z':('strip',cl),'-z':('strip',cl)})
save('CpWaterSection')
reset()
for row in range(5):
    y0=row*0.2; off=0.25 if row%2 else 0.0
    x=-1.0-off
    while x < 0.99:
        a=max(-1.0,x); b=min(1.0,x+0.5)
        if b-a>0.05:
            box(a+0.01,b-0.01,y0,y0+0.19,-0.2,0.2,allf('concrete3',TAN,skip=('-y',)))
            box(a+0.03,b-0.03,y0+0.03,y0+0.17,-0.21,0.21,{'+z':('concrete3',(6,11)),'-z':('concrete3',(5,16))})
        x+=0.5
save('CpSandbagSection')
reset()
for x0 in (-1.0,0.0):
    box(x0+0.01,x0+0.99,0,1.37,-0.5,0.5,allf('concrete3',TAN,skip=('-y',)))
    for x in np.linspace(x0+0.02,x0+0.98,5):
        box(x-0.012,x+0.012,0,1.4,-0.51,0.51,allf('strip',DGREY,skip=('-y',)))
    for y in (0.35,0.7,1.05):
        box(x0+0.02,x0+0.98,y-0.012,y+0.012,-0.512,0.512,{'+z':('strip',DGREY),'-z':('strip',DGREY)})
save('CpHescoSection')
reset()
for i in range(8):
    x0=-1.0+i*0.25; x1=x0+0.25; cl=AMBER if i%2==0 else BLACK
    P=[(0.3,0),(0.18,0.05),(0.06,0.07),(-0.06,0.07),(-0.18,0.05),(-0.3,0)]
    profile_x(P[::-1],x0+0.002,x1-0.002,cl,region='strip')   # 0.6.1: outward (was inside-out)
save('CpBumpSection')

# ======================================================================== 0.4.0 checkpoint pack, stage 2
NAVY=(5,7) if False else ACCENT
def tri(p0,p1,p2,region,style):
    """one triangle, CCW seen from outside"""
    layer,x0,y0,x1,y1=R[region]; ttid,ctid=style
    p=[np.array(q,float) for q in (p0,p1,p2)]
    n=np.cross(p[1]-p[0],p[2]-p[0]); n/=np.linalg.norm(n)
    t=p[1]-p[0]; t/=np.linalg.norm(t); b=np.cross(n,t)
    base=len(verts)
    for q,(s_,tt) in zip(p,((0,0),(1,0),(0.5,1))):
        u=(x0+s_*(x1-x0))/ATLAS; v=1.0-(y1-tt*(y1-y0))/ATLAS
        verts.append(dict(pos=q,n=n,uv=(u,v),tile=ttid+ctid*8,layer=layer,t=t,b=b))
    tris.append((base,base+1,base+2))
def plate(pts,z0,z1,front,back=None,rim=None,region='strip'):
    """convex polygon (x, y points CCW seen from +Z) extruded between z0 and z1"""
    back=back or DGREY; rim=rim or DGREY
    cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
    n=len(pts)
    for i in range(n):
        a=pts[i]; b=pts[(i+1)%n]
        tri((cx,cy,z1),(a[0],a[1],z1),(b[0],b[1],z1),region,front)
        tri((cx,cy,z0),(b[0],b[1],z0),(a[0],a[1],z0),region,back)
        quad((a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1],z1),(a[0],a[1],z1),region,rim)   # 0.6.1: rim faces outward (was inward)
def ngon(cx,cy,r,n,rot=0.0):
    return [(cx+r*math.cos(rot+2*math.pi*i/n),cy+r*math.sin(rot+2*math.pi*i/n)) for i in range(n)]
def ring_z(cx,cy,r0,r1,z0,z1,style,n=24,region='strip'):
    """flat ring facing +Z (and -Z), plus outer rim"""
    for i in range(n):
        a0=2*math.pi*i/n; a1=2*math.pi*(i+1)/n
        p=lambda r,a,z:(cx+r*math.cos(a),cy+r*math.sin(a),z)
        quad(p(r0,a0,z1),p(r1,a0,z1),p(r1,a1,z1),p(r0,a1,z1),region,style) if False else quad(p(r1,a0,z1),p(r1,a1,z1),p(r0,a1,z1),p(r0,a0,z1),region,style)
        quad(p(r1,a1,z0),p(r1,a0,z0),p(r0,a0,z0),p(r0,a1,z0),region,style)
        quad(p(r1,a1,z0),p(r1,a1,z1),p(r1,a0,z1),p(r1,a0,z0),region,style) if False else quad(p(r1,a0,z0),p(r1,a1,z0),p(r1,a1,z1),p(r1,a0,z1),region,style)
def cyl_z(cx,cy,r,z0,z1,style,n=16,region='strip',caps=True):
    """cylinder along Z (a disc / drum)"""
    for i in range(n):
        a0=2*math.pi*i/n; a1=2*math.pi*(i+1)/n
        quad((cx+r*math.cos(a0),cy+r*math.sin(a0),z0),(cx+r*math.cos(a1),cy+r*math.sin(a1),z0),
             (cx+r*math.cos(a1),cy+r*math.sin(a1),z1),(cx+r*math.cos(a0),cy+r*math.sin(a0),z1),region,style)   # 0.6.1: outward (was inward)
    if caps: plate(ngon(cx,cy,r,n),z0,z1,style,style,style,region) if False else None
    if caps:
        for i in range(n):
            a0=2*math.pi*i/n; a1=2*math.pi*(i+1)/n
            tri((cx,cy,z1),(cx+r*math.cos(a0),cy+r*math.sin(a0),z1),(cx+r*math.cos(a1),cy+r*math.sin(a1),z1),region,style)
            tri((cx,cy,z0),(cx+r*math.cos(a1),cy+r*math.sin(a1),z0),(cx+r*math.cos(a0),cy+r*math.sin(a0),z0),region,style)
def cyl_x(x0,x1,cy,cz,r,style,n=12,region='strip',caps=True):
    for i in range(n):
        a0=2*math.pi*i/n; a1=2*math.pi*(i+1)/n
        q0=(cy+r*math.cos(a0),cz+r*math.sin(a0)); q1=(cy+r*math.cos(a1),cz+r*math.sin(a1))
        quad((x0,)+q0,(x0,)+q1,(x1,)+q1,(x1,)+q0,region,style)
        if caps:                                            # 0.6.1: closed ends, facing -X / +X
            tri((x1,cy,cz),(x1,)+q0,(x1,)+q1,region,style)
            tri((x0,cy,cz),(x0,)+q1,(x0,)+q0,region,style)
def pole(h,r=0.06,style=DGREY,foot=True):
    prism(0,0,r,r,0,h,style,n=8)
    if foot: box(-0.16,0.16,0,0.03,-0.16,0.16,allf('strip',DARKS,skip=('-y',)))

# ---- 5x7 block font (made for this mod), letters drawn as small raised blocks on a face facing +Z
FONT={
'A':["01110","10001","10001","11111","10001","10001","10001"],'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01111","10000","10000","10000","10000","10000","01111"],'D':["11110","10001","10001","10001","10001","10001","11110"],
'E':["11111","10000","10000","11110","10000","10000","11111"],'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01111","10000","10000","10011","10001","10001","01111"],'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["11111","00100","00100","00100","00100","00100","11111"],'J':["00111","00010","00010","00010","10010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","11011","10001"],'X':["10001","10001","01010","00100","01010","10001","10001"],
'Y':["10001","10001","01010","00100","00100","00100","00100"],'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10011","10101","10101","10101","11001","01110"],'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],'3':["11110","00001","00001","01110","00001","00001","11110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["00110","01000","10000","11110","10001","10001","01110"],'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],'9':["01110","10001","10001","01111","00001","00010","01100"],
':':["00000","00100","00100","00000","00100","00100","00000"],'.':["00000","00000","00000","00000","00000","01100","01100"],
'-':["00000","00000","00000","01110","00000","00000","00000"],' ':["00000"]*7,'!':["00100","00100","00100","00100","00100","00000","00100"],
}
def text(s,cx,cy,z,h,style,align='c',depth=0.006,face='+z'):
    """block text, letter height h (7 pixel rows), centred on (cx, cy); face '+z' (reads from the front) or '-z'"""
    px=h/7.0; adv=6*px; w=len(s)*adv-px
    x0=cx-w/2 if align=='c' else cx
    for k,ch in enumerate(s):
        g=FONT.get(ch.upper(),FONT[' '])
        for row in range(7):
            line=g[row]; col=0
            while col<5:
                if line[col]=='1':
                    e=col
                    while e<5 and line[e]=='1': e+=1
                    if face=='+z':
                        a=x0+k*adv+col*px; b=x0+k*adv+e*px
                        yt=cy+h/2-row*px
                        box(a,b,yt-px,yt,z,z+depth,{'+z':('strip',style)})
                    else:
                        a=-(x0+k*adv+e*px); b=-(x0+k*adv+col*px)
                        yt=cy+h/2-row*px
                        box(a+2*cx,b+2*cx,yt-px,yt,z-depth,z,{'-z':('strip',style)})
                    col=e
                else: col+=1

# ------------------------------------------------------------------ signs (post + plate, readable from the front, grey back)
SIGN_Y=2.0
def sign_post(h=2.6): pole(h,0.04,DGREY)
reset(); sign_post(2.4)
plate(ngon(0,SIGN_Y,0.42,8,math.pi/8),0.045,0.07,RED,DGREY,WHITE)
plate(ngon(0,SIGN_Y,0.36,8,math.pi/8),0.07,0.072,RED,RED,RED)
ring_z(0,SIGN_Y,0.37,0.40,0.07,0.074,WHITE,n=8) if False else None
text('STOP',0,SIGN_Y,0.072,0.2,WHITE)
save('CpSignStop')
reset(); sign_post(2.4)
plate(ngon(0,SIGN_Y,0.4,24),0.045,0.07,RED,DGREY,DGREY)
box(-0.28,0.28,SIGN_Y-0.07,SIGN_Y+0.07,0.07,0.078,{'+z':('strip',WHITE),'+y':('strip',WHITE),'-y':('strip',WHITE),'+x':('strip',WHITE),'-x':('strip',WHITE)})
save('CpSignNoEntry')
reset(); sign_post(2.2)
box(-0.55,0.55,1.55,2.05,0.045,0.07,{'+z':('strip',ACCENT),'-z':('strip',DGREY),'+y':('strip',DGREY),'-y':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY)})
box(-0.5,0.5,1.6,2.0,0.07,0.072,{'+z':('strip',WHITE)})
text('STAFF',0,1.89,0.072,0.12,BLACK); text('ONLY',0,1.71,0.072,0.12,BLACK)
save('CpSignStaff')
def limit_sign(t):
    reset(); sign_post(2.4)
    plate(ngon(0,SIGN_Y,0.4,24),0.045,0.07,RED,DGREY,DGREY)
    plate(ngon(0,SIGN_Y,0.32,24),0.07,0.073,WHITE,WHITE,WHITE)
    text(t,0,SIGN_Y,0.073,0.15,BLACK)
limit_sign('4.4M'); save('CpSignHeight')
limit_sign('20T'); save('CpSignWeight')
reset(); sign_post(1.6)
plate([(-0.45,1.05),(0.45,1.05),(0,1.75)],0.045,0.07,RED,DGREY,DGREY)
plate([(-0.35,1.11),(0.35,1.11),(0,1.63)],0.07,0.073,WHITE,WHITE,WHITE)
text('MINES',0,1.25,0.073,0.1,BLACK); text('!',0,1.45,0.073,0.13,RED)
box(-0.5,0.5,0.6,0.9,0.045,0.07,{'+z':('strip',RED),'-z':('strip',DGREY),'+y':('strip',DGREY),'-y':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY)})
text('DANGER',0,0.75,0.07,0.12,WHITE)
save('CpSignMines')
# minefield tape (run, 2 m): stake at -X and a red / white tape at knee and waist height
reset()
box(-1.02,-0.98,0,1.0,-0.02,0.02,allf('strip',DARKS,skip=('-y',)))
for y in (0.45,0.9): stripes_x(-0.98,1.0,y-0.03,y+0.03,-0.004,0.004,0.25,RED,WHITE)
save('CpTapeSection')

# ------------------------------------------------------------------ roller shutter door (4 m opening, 3.5 m high)
reset()
for sx in (-1,1):
    box(sx*2.0,sx*2.0+sx*0.15 if False else sx*2.15,0,3.5,-0.12,0.12,allf('wall5',PANEL,skip=('-y',))) if False else \
    box(min(sx*2.0,sx*2.18),max(sx*2.0,sx*2.18),0,3.55,-0.12,0.12,allf('strip',DGREY,skip=('-y',)))
box(-2.25,2.25,3.5,4.0,-0.3,0.2,allf('wall5',PANEL))
box(-2.26,2.26,3.6,3.68,-0.31,0.21,allf('strip',ACCENT,skip=('+y','-y')))
stripes_y(1.95,2.181,0,0.6,0.121,0.125,0.15,BLACK,AMBER) if False else None
box(2.2,2.42,1.1,1.5,0.0,0.12,{'+z':('btnRG',PANEL),'+x':('strip',DGREY),'-x':('strip',DGREY),'+y':('strip',DGREY),'-y':('strip',DGREY)})
save('CpShutterFrame')
reset()
for k in range(35):
    y1=-k*0.1; y0=y1-0.1
    box(-2.0,2.0,y0+0.005,y1,-0.03,0.03,{'+z':('vpanel5',GREY),'-z':('vpanel5',GREY)})
box(-2.0,2.0,-3.5,-3.45,-0.045,0.045,allf('strip',DGREY))
save('CpShutterCurtain')

# ------------------------------------------------------------------ revolving door (drum radius 1.1 m, entrances front / back)
reset()
RD=1.1
for side in (0,math.pi):
    for i in range(6):
        a0=side-math.radians(55)+math.radians(110)*i/6; a1=side-math.radians(55)+math.radians(110)*(i+1)/6
        p=lambda a,y:(RD*math.cos(a),y,-RD*math.sin(a))
        quad(p(a1,0.05),p(a0,0.05),p(a0,2.35),p(a1,2.35),'plain1',GLASS)
        quad(p(a0,0.05),p(a1,0.05),p(a1,2.35),p(a0,2.35),'plain1',GLASS)
    for a in (side-math.radians(55),side+math.radians(55)):
        x=RD*math.cos(a); z=-RD*math.sin(a); box(x-0.05,x+0.05,0,2.4,z-0.05,z+0.05,allf('strip',DGREY))
prism(0,0,RD+0.12,RD+0.12,2.35,2.6,PANEL,n=24)
prism(0,0,RD+0.125,RD+0.125,2.45,2.52,ACCENT,n=24,top=False)
prism(0,0,RD+0.05,RD+0.05,0,0.04,DGREY,n=24)
save('CpRevolvingDrum')
reset()
prism(0,0,0.06,0.06,0.04,2.35,DGREY,n=8)
for k in range(4):
    a=math.pi/4+k*math.pi/2; c,s_=math.cos(a),-math.sin(a)
    q=lambda r,y:(r*c,y,r*s_)
    quad(q(0.06,0.08),q(1.04,0.08),q(1.04,2.3),q(0.06,2.3),'plain1',GLASS); quad(q(1.04,0.08),q(0.06,0.08),q(0.06,2.3),q(1.04,2.3),'plain1',GLASS)
    bar(q(1.0,0.06),q(1.0,2.32),0.025,'strip',DGREY); bar(q(0.06,1.0),q(1.0,1.0),0.015,'strip',METAL)
save('CpRevolvingWings')

# ------------------------------------------------------------------ security airlock (1.6 m x 2.6 m, doors front / back)
reset()
for sx in (-1,1):
    x=sx*0.8
    for z in (-1.3,0,1.3): box(x-0.05,x+0.05,0,2.5,z-0.05,z+0.05,allf('strip',DGREY))
    for z0,z1 in ((-1.25,-0.05),(0.05,1.25)):
        box(x-0.01,x+0.01,0.05,2.45,z0,z1,allf('plain1',GLASS,skip=('+y','-y')))
for z in (-1.3,1.3):
    box(-0.85,0.85,2.2,2.6,z-0.08,z+0.08,allf('wall5',PANEL))
    box(-0.8,-0.5,0,2.2,z-0.06,z+0.06,allf('wall5',PANEL,skip=('-y',)))
    box(0.5,0.8,0,2.2,z-0.06,z+0.06,allf('wall5',PANEL,skip=('-y',)))
    box(0.55,0.75,1.2,1.4,z-0.07,z+0.07,{'+z':('btnRG',DECAL),'-z':('btnRG',DECAL)})
    box(1.55,1.6,0,2.2,z-0.03,z+0.03,allf('strip',DGREY,skip=('-y',)))            # door pocket post
    box(0.8,1.6,2.15,2.2,z-0.03,z+0.03,allf('strip',DGREY))
box(-0.85,0.85,2.5,2.56,-1.35,1.35,allf('wall5',PANEL))
box(-0.86,0.86,2.52,2.55,-1.36,1.36,allf('strip',ACCENT,skip=('+y','-y')))
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-0.8,0.8,0,0.02,-1.3,1.3,f)
save('CpAirlockBody')
def airdoor(name):
    reset()
    box(-0.5,0.5,0,2.2,-0.025,0.025,allf('wall5',GREY))
    box(-0.4,0.4,1.0,2.0,-0.027,0.027,{'+z':('plain1',GLASS),'-z':('plain1',GLASS)})
    box(-0.45,-0.42,0.9,1.2,-0.05,0.05,allf('strip',METAL))
    save(name)
airdoor('CpAirlockDoorA'); airdoor('CpAirlockDoorB')
reset(); box(-0.08,0.08,0,0.08,-0.04,0.04,allf('strip',GREEN)); save('CpAirlockLampA')
reset(); box(-0.08,0.08,0,0.08,-0.04,0.04,allf('strip',GREEN)); save('CpAirlockLampB')
reset(); box(-0.08,0.08,0,0.08,-0.04,0.04,allf('strip',RED)); save('CpAirlockLampRedA')
reset(); box(-0.08,0.08,0,0.08,-0.04,0.04,allf('strip',RED)); save('CpAirlockLampRedB')

# ------------------------------------------------------------------ bank vault door (4 m wall, 2.4 m round door on a hinge)
reset()
CW=(5,13)
VC=1.25   # door centre height
box(-2.0,-1.25,0,3.4,-0.3,0.3,allf('concrete3',CONC,skip=('-y',)))
box(1.25,2.0,0,3.4,-0.3,0.3,allf('concrete3',CONC,skip=('-y',)))
box(-1.25,1.25,2.5,3.4,-0.3,0.3,allf('concrete3',CONC,skip=('-y',)))
box(-1.25,1.25,-0.02,0.0,-0.3,0.3,{'+y':('tread3',METAL)})
for qx,qy,a0 in ((1.25,2.5,0),(-1.25,2.5,90),(-1.25,0.0,180),(1.25,0.0,270)):     # round the square hole off
    for i in range(6):
        b0=math.radians(a0+15*i); b1=math.radians(a0+15*(i+1))
        p0=(1.2*math.cos(b0),VC+1.2*math.sin(b0)); p1=(1.2*math.cos(b1),VC+1.2*math.sin(b1))
        p0=(p0[0],min(max(p0[1],0.0),2.5)); p1=(p1[0],min(max(p1[1],0.0),2.5))
        tri((qx,qy,0.3),p1+(0.3,),p0+(0.3,),'concrete3',CONC)
        tri((qx,qy,-0.3),p0+(-0.3,),p1+(-0.3,),'concrete3',CONC)
        quad(p1+(-0.3,),p0+(-0.3,),p0+(0.3,),p1+(0.3,),'concrete3',CONC_L)
ring_z(0,VC,1.12,1.35,0.3,0.34,METAL,n=24)
ring_z(0,VC,1.12,1.35,-0.34,-0.3,METAL,n=24) if False else None
for y in (0.6,1.9): box(-1.42,-1.3,y-0.15,y+0.15,0.3,0.4,allf('strip',DGREY))           # hinge blocks
save('CpVaultFrame')
reset()
cyl_z(1.25,0,1.18,0.2,0.62,METAL,n=24)
ring_z(1.25,0,0.95,1.1,0.62,0.64,GREY,n=24)
cyl_z(1.25,0,0.35,0.62,0.7,DGREY,n=12)
for k in range(3):
    a=k*math.pi/3
    bar((1.25+0.65*math.cos(a),0.65*math.sin(a),0.78),(1.25-0.65*math.cos(a),-0.65*math.sin(a),0.78),0.03,'strip',METAL)
prism(1.25,0.78,0.05,0.05,-0.08,0.08,DGREY) if False else box(1.2,1.3,-0.05,0.05,0.68,0.8,allf('strip',DGREY))
for k in range(12):
    a=2*math.pi*k/12; x=1.25+1.18*math.cos(a); y=1.18*math.sin(a)
    box(x-0.06,x+0.06,y-0.06,y+0.06,0.28,0.5,allf('strip',METAL)) if False else None
for y in (-0.65,0.65): box(-0.05,0.25,y-0.12,y+0.12,0.35,0.5,allf('strip',DGREY))        # hinge arms
save('CpVaultDoor')

# ------------------------------------------------------------------ sliding prison bar door (opening x -1.2..0.1, fixed bars to +X)
reset()
for x in (-1.3,0.15,1.4): box(x-0.06,x+0.06,0,2.5,-0.08,0.08,allf('strip',DGREY))
box(-1.36,1.46,2.4,2.55,-0.1,0.1,allf('strip',DGREY))
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-1.3,1.4,0,0.02,-0.18,-0.04,f)
for i in range(9):
    x=0.28+i*0.13; box(x-0.015,x+0.015,0,2.4,-0.015,0.015,allf('strip',METAL,skip=('+y','-y')))
for y in (0.15,1.1,2.25): box(0.21,1.34,y-0.025,y+0.025,-0.03,0.03,allf('strip',DGREY))
save('CpPrisonFrame')
reset()
for i in range(10):
    x=-1.18+i*0.13; box(x-0.015,x+0.015,0.03,2.33,-0.015,0.015,allf('strip',METAL,skip=('+y','-y')))
for y in (0.12,1.1,2.3): box(-1.22,0.07,y-0.03,y+0.03,-0.03,0.03,allf('strip',DGREY))
box(-1.25,-1.18,0.95,1.25,-0.06,0.06,allf('strip',DGREY))
box(-1.22,0.07,0.03,0.09,-0.025,0.025,allf('strip',DGREY))
save('CpPrisonDoor')

# ------------------------------------------------------------------ siren mast (use: on / off, wails while on)
reset()
pole(4.0,0.07)
box(-0.25,0.25,3.6,3.9,-0.2,0.2,allf('wall5',GREY))
for sx in (-1,1):
    bar((sx*0.25,3.75,0),(sx*0.7,3.75,0),0.11,'strip',DGREY)
    bar((sx*0.6,3.75,0),(sx*0.72,3.75,0),0.2,'strip',BLACK)
box(-0.12,0.12,3.9,3.95,-0.12,0.12,allf('strip',DGREY))
save('CpSirenMast')
reset(); prism(0,0,0.11,0.1,3.95,4.15,RED,n=10); prism(0,0,0.1,0.0,4.15,4.2,RED,n=10)
save('CpSirenGlow')
reset(); box(-0.02,0.08,3.97,4.13,-0.07,0.07,allf('strip',WHITE)); save('CpSirenMirror')

# ------------------------------------------------------------------ rotating radar mast (lattice mast, 7 m, dish on top)
reset()
for sx in (-1,1):
    for sz in (-1,1):
        bar((sx*0.5,0,sz*0.5),(sx*0.18,6.3,sz*0.18),0.035,'strip',DGREY)
for j in range(6):
    y0=j*1.05; y1=y0+1.05; w0=0.5-0.32*y0/6.3; w1=0.5-0.32*y1/6.3
    for sx in (-1,1):
        bar((sx*w0,y0,-w0),(sx*w1,y1,w1),0.015,'strip',METAL); bar((-w0,y0,sx*w0),(w1,y1,sx*w1),0.015,'strip',METAL)
box(-0.5,0.5,6.3,6.4,-0.5,0.5,allf('tread3',METAL)); box(-0.15,0.15,6.4,6.7,-0.15,0.15,allf('wall5',PANEL))
for sx in (-1,1): box(-0.55,0.55,6.4,6.85,sx*0.5-0.02,sx*0.5+0.02,allf('strip',METAL,skip=('-y',))) if False else box(-0.52,0.52,6.75,6.8,sx*0.52-0.02,sx*0.52+0.02,allf('strip',METAL))
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-0.65,0.65,0,0.05,-0.65,0.65,f)
save('CpRadarMast')
reset()
box(-0.08,0.08,6.7,7.0,-0.08,0.08,allf('strip',DGREY))
for i in range(8):
    x0=-1.6+i*0.4; x1=x0+0.4
    zc0=-0.12*((x0/1.6)**2); zc1=-0.12*((x1/1.6)**2)
    quad((x0,6.95,0.25+zc0),(x1,6.95,0.25+zc1),(x1,7.45,0.25+zc1),(x0,7.45,0.25+zc0),'truss3',METAL)
    quad((x1,6.95,0.22+zc1),(x0,6.95,0.22+zc0),(x0,7.45,0.22+zc0),(x1,7.45,0.22+zc1),'strip',GREY)
bar((0,7.2,0),(0,7.2,0.23),0.05,'strip',DGREY)
box(-0.2,0.2,6.98,7.12,-0.25,0.0,allf('wall5',PANEL))
save('CpRadarDish')

# ------------------------------------------------------------------ X-ray baggage scanner with conveyor (3.6 m)
reset()
box(-0.65,0.65,0,1.75,-0.55,0.55,allf('wall5',PANEL,skip=('-y',)))
box(-0.66,0.66,1.45,1.55,-0.56,0.56,allf('strip',ACCENT,skip=('+y','-y')))
for sx in (-1,1):                                                                     # tunnel mouths + lead curtains
    x=sx*0.651
    box(min(x,x+sx*0.01),max(x,x+sx*0.01),0.75,1.25,-0.42,0.42,{('+x' if sx>0 else '-x'):('vpanel5',BLACK)})
for sx in (-1,1):                                                                     # roller beds
    x0,x1=(0.65,1.8) if sx>0 else (-1.8,-0.65)
    box(x0,x1,0.72,0.78,-0.42,0.42,{'+y':('tread3',BLACK),'+z':('strip',DGREY),'-z':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY)})
    for z in (-0.4,0.4):
        for x in (x0+0.15,x1-0.15): box(x-0.03,x+0.03,0,0.72,z-0.03,z+0.03,allf('strip',DGREY,skip=('-y',)))
        box(x0,x1,0.78,0.84,z-0.02,z+0.02,allf('strip',METAL))
box(0.7,1.2,0,0.9,0.6,1.1,allf('wall5',GREY,skip=('-y',)))                           # operator desk + monitor
box(0.82,1.08,0.9,1.25,0.8,0.86,{'-z':('strip',DGREY),'+z':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY),'+y':('strip',DGREY)})
box(0.85,1.05,0.95,1.2,0.79,0.8,{'-z':('wall5screen',BLACK)})
text('X-RAY',0,1.62,0.551,0.1,WHITE)
save('CpXrayBody')
reset(); box(0.85,1.05,0.95,1.2,0.785,0.79,{'-z':('wall5screen',(6,8))}); save('CpXrayScreen')
reset()
box(-0.3,0.3,0.84,1.14,-0.2,0.2,allf('wall5',RED))
box(-0.1,0.1,1.14,1.18,-0.03,0.03,allf('strip',BLACK))
save('CpXrayBag')

# ======================================================================== from the 50-idea list
# hand scanner stand (works like a control panel)
reset(); prism(0,0,0.09,0.07,0,1.1,DGREY,n=8)
box(-0.16,0.16,1.1,1.16,-0.14,0.14,allf('strip',BLACK))
box(-0.12,0.12,1.16,1.17,-0.1,0.1,{'+y':('plain1',GLASS)})
box(-0.07,0.07,1.12,1.26,-0.15,-0.13,{'+z':('btnRG',DECAL),'-z':('strip',DGREY)})
save('CpHandScanner')
# body scanner (walk-in, beeps like the detector)
reset()
for sx in (-1,1):
    for i in range(5):
        a0=math.radians(-60+24*i); a1=math.radians(-60+24*(i+1))
        p=lambda a,y:(sx*0.75*math.cos(a),y,0.75*math.sin(a))
        if sx>0: quad(p(a1,0.1),p(a0,0.1),p(a0,2.2),p(a1,2.2),'wall5',PANEL); quad(p(a0,0.1),p(a1,0.1),p(a1,2.2),p(a0,2.2),'vpanel5',GREY)
        else: quad(p(a0,0.1),p(a1,0.1),p(a1,2.2),p(a0,2.2),'wall5',PANEL); quad(p(a1,0.1),p(a0,0.1),p(a0,2.2),p(a1,2.2),'vpanel5',GREY)
prism(0,0,0.85,0.85,2.2,2.35,PANEL,n=16); prism(0,0,0.86,0.86,2.25,2.3,ACCENT,n=16,top=False)
prism(0,0,0.8,0.8,0,0.1,DGREY,n=16)
box(-0.2,0.2,0.1,0.11,-0.15,0.15,{'+y':('caution2',DECAL)})
save('CpBodyScanner')
reset(); box(-0.12,0.12,2.35,2.43,-0.12,0.12,allf('strip',RED)); save('CpBodyLamp')
# security glass counter (2 m, glazed, with speaking grille and pass tray)
reset()
box(-1.0,1.0,0,1.05,-0.3,0.3,allf('wall5',PANEL,skip=('-y',)))
box(-1.02,1.02,1.05,1.1,-0.4,0.4,allf('strip',GREY))
box(-1.0,1.0,1.1,2.4,-0.02,0.02,allf('plain1',GLASS))
for x in (-1.0,0.0,1.0): box(x-0.03,x+0.03,1.1,2.45,-0.04,0.04,allf('strip',DGREY))
box(-1.03,1.03,2.4,2.48,-0.06,0.06,allf('strip',DGREY))
cyl_z(-0.5,1.55,0.08,0.02,0.025,METAL,n=12); cyl_z(0.5,1.55,0.08,0.02,0.025,METAL,n=12)
box(-0.75,-0.25,1.06,1.11,-0.25,0.25,allf('strip',METAL)); box(0.25,0.75,1.06,1.11,-0.25,0.25,allf('strip',METAL))
save('CpGlassCounter')
# ticket machine (metro)
reset()
box(-0.4,0.4,0,1.8,-0.3,0.3,allf('wall5',ACCENT,skip=('-y',)))
box(-0.42,0.42,1.8,1.86,-0.32,0.32,allf('strip',DGREY))
box(-0.3,0.3,1.1,1.6,0.3,0.31,{'+z':('wall5screen',BLACK)})
box(-0.3,0.3,0.75,1.0,0.3,0.33,{'+z':('keypad',PANEL),'+y':('strip',DGREY),'-y':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY)})
box(-0.15,0.15,0.35,0.5,0.3,0.34,{'+z':('slots',DECAL),'+y':('strip',DGREY),'-y':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY)})
text('TICKETS',0,1.7,0.3,0.07,WHITE)
save('CpTicketMachine')
# parking pay machine
reset()
box(-0.25,0.25,0,1.5,-0.2,0.2,allf('wall5',YELLOW,skip=('-y',)))
box(-0.27,0.27,1.5,1.6,-0.24,0.24,allf('strip',DGREY))
box(-0.18,0.18,1.05,1.35,0.2,0.21,{'+z':('wall5screen',BLACK)})
box(-0.18,0.18,0.7,0.95,0.2,0.23,{'+z':('keypad',PANEL),'+y':('strip',DGREY),'-y':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY)})
box(-0.3,0.3,1.6,2.2,-0.03,0.03,allf('strip',ACCENT)); text('P',0,1.9,0.03,0.4,WHITE); text('P',0,1.9,-0.03,0.4,WHITE,face='-z')
save('CpParkingMachine')
# floor inspection hatch (use: open / close)
reset()
box(-0.6,0.6,0,0.05,-0.6,-0.5,allf('strip',DGREY)); box(-0.6,0.6,0,0.05,0.5,0.6,allf('strip',DGREY))
box(-0.6,-0.5,0,0.05,-0.5,0.5,allf('strip',DGREY)); box(0.5,0.6,0,0.05,-0.5,0.5,allf('strip',DGREY))
box(-0.5,0.5,-0.02,-0.01,-0.5,0.5,{'+y':('vent5',BLACK)})
save('CpHatchFrame')
reset()
box(-0.5,0.5,0,0.04,0,1.0,{'+y':('tread3',METAL),'-y':('strip',DGREY),'+x':('strip',DGREY),'-x':('strip',DGREY),'+z':('strip',DGREY),'-z':('strip',DGREY)})
box(-0.15,0.15,0.04,0.07,0.85,0.9,allf('strip',YELLOW))
save('CpHatchLid')
# truck weighbridge (3 x 8 m, drive over it) with a display post
reset()
f={'+y':('tread3',METAL),'+x':('strip',DGREY),'-x':('strip',DGREY),'+z':('strip',DGREY),'-z':('strip',DGREY)}
box(-1.5,1.5,0,0.12,-4.0,4.0,f)
for sz in (-1,1):
    quad((-1.5,0.12,sz*4.0),(1.5,0.12,sz*4.0),(1.5,0.0,sz*4.6),(-1.5,0.0,sz*4.6),'tread3',DGREY) if sz>0 else quad((1.5,0.12,-4.0),(-1.5,0.12,-4.0),(-1.5,0.0,-4.6),(1.5,0.0,-4.6),'tread3',DGREY)
for sx in (-1,1): stripes_y(sx*1.5-0.05,sx*1.5+0.05,0,0.4,-4.0,-3.9,0.1,BLACK,YELLOW) if False else stripes_x(-1.5,1.5,0.12,0.13,sx*3.95-0.05,sx*3.95+0.05,0.3,BLACK,YELLOW)
box(2.0,2.12,0,2.0,-0.06,0.06,allf('strip',DGREY,skip=('-y',)))
box(1.85,2.27,2.0,2.5,-0.1,0.1,allf('wall5',PANEL)); box(1.9,2.22,2.1,2.4,-0.105,0.105,{'+z':('wall5screen',BLACK),'-z':('wall5screen',BLACK)})
text('00.0T',2.06,2.25,0.105,0.08,(5,9))
save('CpWeighbridge')
# under-vehicle scanner (flat ramp with camera slot, two lamp posts)
reset()
quad((-1.5,0,0.5),(1.5,0,0.5),(1.5,0.08,0.15),(-1.5,0.08,0.15),'tread3',DGREY)
box(-1.5,1.5,0,0.08,-0.15,0.15,{'+y':('strip',BLACK),'+x':('strip',DGREY),'-x':('strip',DGREY)})
quad((1.5,0,-0.5),(-1.5,0,-0.5),(-1.5,0.08,-0.15),(1.5,0.08,-0.15),'tread3',DGREY)
box(-1.4,1.4,0.08,0.085,-0.05,0.05,{'+y':('plain1',GLASS)})
for sx in (-1,1):
    box(sx*1.9-0.05,sx*1.9+0.05,0,1.2,-0.05,0.05,allf('strip',DGREY,skip=('-y',)))
    box(sx*1.9-0.08,sx*1.9+0.08,1.2,1.35,-0.08,0.08,allf('strip',YELLOW))
save('CpUnderScanner')
# rumble strips (run, 2 m) and stop line (run, 2 m) - flat, drive / walk over
reset()
for i in range(8):
    x=-0.94+i*0.25; box(x-0.06,x+0.06,0,0.025,-0.5,0.5,{'+y':('strip',WHITE),'+x':('strip',WHITE),'-x':('strip',WHITE),'+z':('strip',WHITE),'-z':('strip',WHITE)})
save('CpRumbleSection')
reset(); box(-1.0,1.0,0,0.03,-0.1,0.1,{'+y':('strip',YELLOW)}); save('CpLineSection')   # 0.6.0: 3 cm (was 1.2 cm, sank into uneven ground)
# floor arrow marking
reset()
for y0 in (0.0,):
    box(-0.15,0.15,0,0.03,-0.6,0.3,{'+y':('strip',YELLOW)})                       # 0.6.0: raised to 3 cm
    tri((0.45,0.03,0.3),(-0.45,0.03,0.3),(0,0.03,0.9),'strip',YELLOW)
save('CpFloorArrow')
# fixed bollard
reset(); prism(0,0,0.11,0.11,0,0.95,DGREY,n=10); prism(0,0,0.115,0.115,0.7,0.8,YELLOW,n=10,top=False); prism(0,0,0.11,0.06,0.95,1.0,DGREY,n=10)
save('CpBollardFixed')
# tyre stack barricade
reset()
for x in (-0.65,0.0,0.65):
    for j in range(3 if x!=0.0 else 4):
        y=j*0.24
        prism(x,0,0.33,0.33,y,y+0.22,BLACK,n=12,top=False); prism(x,0,0.18,0.18,y+0.21,y+0.22,DGREY,n=12)
        prism(x,0,0.33,0.18,y+0.22,y+0.23,BLACK,n=12,top=False)
save('CpTyreStack')
# car wash gate (use: brushes spin)
reset()
for sx in (-1,1): box(sx*2.3-0.15,sx*2.3+0.15,0,3.4,-0.3,0.3,allf('wall5',PANEL,skip=('-y',)))
box(-2.45,2.45,3.4,3.8,-0.35,0.35,allf('wall5',PANEL)); box(-2.46,2.46,3.5,3.6,-0.36,0.36,allf('strip',ACCENT,skip=('+y','-y')))
for x in (-1.4,1.4): box(x-0.08,x+0.08,3.2,3.4,-0.08,0.08,allf('strip',DGREY))
text('CAR WASH',0,3.6,0.351,0.16,WHITE)
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL)
for sx in (-1,1): box(sx*1.1-0.15,sx*1.1+0.15,0,0.04,-2.0,2.0,f)
save('CpCarWashFrame')
reset()
prism(0,0,0.05,0.05,0.2,3.2,DGREY,n=6)
for j in range(12):
    y=0.25+j*0.25
    for k in range(6):
        a=k*math.pi/3+j*0.3
        bar((0,y,0),(0.42*math.cos(a),y+0.05,-0.42*math.sin(a)),0.05,'strip',(5,3) if j%2 else ACCENT)
save('CpCarWashBrush')
# toll booth with canopy (two lanes, 8 m canopy)
reset()
box(-0.6,0.6,0,0.25,-2.4,2.4,allf('concrete3',CONC,skip=('-y',)))
for sz in (-1,1): quad((-0.6,0.25,sz*2.4),(0.6,0.25,sz*2.4),(0.0,0.25,sz*3.0),(0.0,0.25,sz*3.0+0.001),'strip',YELLOW) if False else None
stripes_y(-0.61,0.61,0,0.25,-2.41,-2.39,0.125,BLACK,YELLOW) if False else stripes_x(-0.6,0.6,0.25,0.26,-2.4,-2.2,0.2,BLACK,YELLOW)
box(-0.5,0.5,0.25,1.2,-0.9,0.9,allf('wall5',PANEL,skip=('-y',)))
box(-0.5,0.5,1.2,2.4,-0.9,0.9,{'+x':('plain1',GLASS),'-x':('plain1',GLASS),'+z':('plain1',GLASS),'-z':('plain1',GLASS)})
box(-0.55,0.55,2.4,2.6,-0.95,0.95,allf('wall5',PANEL))
for sz in (-1,1): box(-0.12,0.12,0.25,5.0,sz*2.1-0.12,sz*2.1+0.12,allf('strip',DGREY))
box(-4.2,4.2,5.0,5.4,-2.6,2.6,{'+y':('wall5',PANEL),'-y':('vpanel5',GREY),'+x':('strip',ACCENT),'-x':('strip',ACCENT),'+z':('strip',ACCENT),'-z':('strip',ACCENT)})
text('TOLL',2.1,5.2,2.6,0.25,WHITE); text('TOLL',-2.1,5.2,2.6,0.25,WHITE)
for x in (-2.1,2.1): box(x-0.12,x+0.12,4.75,5.0,2.5,2.6,{'+z':('btnRG',DECAL)})
save('CpTollBooth')
# armored checkpoint bunker (3 x 3 m, firing slits, door at the back)
reset()
T=0.35
box(-1.5,1.5,0,2.4,1.5-T,1.5,{'+z':('concrete3',CONC),'-z':('concrete3',CONC_L),'+y':('concrete3',CONC),'+x':('concrete3',CONC),'-x':('concrete3',CONC)}) if False else None
def cwall(x0,x1,z0,z1,y0=0.0,y1=2.4): box(x0,x1,y0,y1,z0,z1,allf('concrete3',CONC,skip=('-y',)))
cwall(-1.5,1.5,1.15,1.5,0,1.1); cwall(-1.5,1.5,1.15,1.5,1.35,2.4)                     # front with slit
cwall(-1.5,-1.15,-1.5,1.15,0,1.1); cwall(-1.5,-1.15,-1.5,1.15,1.35,2.4)
cwall(1.15,1.5,-1.5,1.15,0,1.1); cwall(1.15,1.5,-1.5,1.15,1.35,2.4)
for x0,x1 in ((-1.5,-1.15),(1.15,1.5)): cwall(x0,x1,-1.5,1.15,1.1,1.35) if False else None
for z in (-1.0,0.6): cwall(-1.5,-1.15,z,z+0.4,1.1,1.35); cwall(1.15,1.5,z,z+0.4,1.1,1.35)
cwall(-1.0,1.0,1.15,1.5,1.1,1.35) if False else (cwall(-1.5,-0.7,1.15,1.5,1.1,1.35),cwall(0.7,1.5,1.15,1.5,1.1,1.35))
cwall(-1.5,-0.45,-1.5,-1.15); cwall(0.45,1.5,-1.5,-1.15); cwall(-0.45,0.45,-1.5,-1.15,2.1,2.4)
box(-1.7,1.7,2.4,2.75,-1.7,1.7,allf('concrete3',CONC))
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-1.15,1.15,0,0.03,-1.15,1.15,f)
for x in (-1.0,0.0,1.0): box(x-0.25,x+0.25,2.75,2.95,-1.6+0.0,-1.3,allf('concrete3',TAN)) if False else None
save('CpBunker')
# sandbag MG nest (ring with an opening at the back, decor)
reset()
for i in range(10):
    a0=math.radians(-60+i*30); a1=a0+math.radians(30)
    if -150<math.degrees(a0)-90<-30 and False: continue
    for row in range(4):
        y0=row*0.22; rr=1.3-row*0.03
        p=lambda a,r,y:(r*math.cos(a),y,-r*math.sin(a))
        off=math.radians(15) if row%2 else 0
        b0=a0+off; b1=a1+off
        # 0.6.1: outer wall, inner wall and top were inside-out (see-through from outside): reversed
        quad(p(b1,rr+0.2,y0+0.2),p(b0,rr+0.2,y0+0.2),p(b0,rr+0.2,y0),p(b1,rr+0.2,y0),'concrete3',TAN)
        quad(p(b0,rr-0.2,y0+0.2),p(b1,rr-0.2,y0+0.2),p(b1,rr-0.2,y0),p(b0,rr-0.2,y0),'concrete3',TAN)
        quad(p(b0,rr+0.2,y0+0.2),p(b1,rr+0.2,y0+0.2),p(b1,rr-0.2,y0+0.2),p(b0,rr-0.2,y0+0.2),'concrete3',TAN)
        for b in (b0,b1): quad(p(b,rr-0.2,y0),p(b,rr+0.2,y0),p(b,rr+0.2,y0+0.2),p(b,rr-0.2,y0+0.2),'concrete3',(6,11)) if b==b0 else quad(p(b,rr+0.2,y0),p(b,rr-0.2,y0),p(b,rr-0.2,y0+0.2),p(b,rr+0.2,y0+0.2),'concrete3',(6,11))
box(-0.08,0.08,0,0.95,-0.1,0.06,allf('strip',DGREY))                                    # tripod mount (no weapon)
save('CpMgNest')
# camouflage net on a frame (4 x 4 m)
reset()
for sx in (-1,1):
    for sz in (-1,1): box(sx*2.0-0.04,sx*2.0+0.04,0,2.6,sz*2.0-0.04,sz*2.0+0.04,allf('strip',DGREY,skip=('-y',)))
N=6
for i in range(N):
    for j in range(N):
        def P_(a,b):
            x=-2.1+4.2*a/N; z=-2.1+4.2*b/N
            y=2.6-0.25*math.sin(math.pi*a/N)*math.sin(math.pi*b/N)+0.05*((a*7+b*3)%3)
            return (x,y,z)
        c=OLIVE if (i+j)%3 else (6,3)
        quad(P_(i,j+1),P_(i+1,j+1),P_(i+1,j),P_(i,j),'vent5',c); quad(P_(i,j),P_(i+1,j),P_(i+1,j+1),P_(i,j+1),'vent5',c)
save('CpCamoNet')
# checkpoint container with windows and a door (6.1 x 2.4 m)
reset()
CL=3.05; CWD=1.22
def cpanel(x0,x1,z,y0=0.0,y1=2.59,face='+z'):
    box(x0,x1,y0,y1,z-0.03,z+0.03,{'+z':('vpanel5',OLIVE),'-z':('vpanel5',OLIVE),'+y':('strip',OLIVE),'+x':('strip',OLIVE),'-x':('strip',OLIVE)})
cpanel(-CL,-1.6,CWD); cpanel(-0.6,0.6,CWD); cpanel(1.6,CL,CWD)
for x0,x1 in ((-1.6,-0.6),(0.6,1.6)):
    cpanel(x0,x1,CWD,0,1.1); cpanel(x0,x1,CWD,2.1,2.59)
    box(x0,x1,1.1,2.1,CWD-0.01,CWD+0.01,{'+z':('plain1',GLASS),'-z':('plain1',GLASS)})
cpanel(-CL,-0.7,-CWD); cpanel(0.3,CL,-CWD); cpanel(-0.7,0.3,-CWD,2.15,2.59)
box(-CL,-CL+0.06,0,2.59,-CWD,CWD,allf('vpanel5',OLIVE)); box(CL-0.06,CL,0,2.59,-CWD,CWD,allf('vpanel5',OLIVE))
box(-CL,CL,2.59,2.65,-CWD-0.03,CWD+0.03,allf('strip',OLIVE))
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-CL,CL,0,0.04,-CWD,CWD,f)
box(-0.75,0.35,2.15,2.2,-CWD-0.3,-CWD,allf('strip',DGREY))
save('CpCpContainer')
# steel plate wall (run, 2 m x 2.5 m)
reset()
box(-1.0,1.0,0,2.5,-0.03,0.03,{'+z':('vpanel5',DGREY),'-z':('vpanel5',DGREY),'+y':('strip',DGREY)})
box(-1.02,-0.94,0,2.55,-0.08,0.08,allf('strip',DARKS,skip=('-y',)))
for y in (0.5,1.9): box(-0.94,1.0,y-0.04,y+0.04,-0.06,-0.03,allf('strip',DARKS))
box(-1.15,-0.81,0,0.03,-0.3,0.3,allf('strip',DARKS,skip=('-y',)))
save('CpSteelSection')
# glass wall section (run, 2 m x 2.5 m)
reset()
box(-0.98,0.98,0.06,2.44,-0.012,0.012,allf('plain1',GLASS,skip=('+y','-y')))
box(-1.0,-0.95,0,2.5,-0.04,0.04,allf('strip',DGREY))
box(-1.0,1.0,0,0.06,-0.04,0.04,allf('strip',DGREY)); box(-1.0,1.0,2.44,2.5,-0.04,0.04,allf('strip',DGREY))
save('CpGlassSection')
# departure board (free standing, 3 m)
reset()
for sx in (-1,1): box(sx*1.4-0.05,sx*1.4+0.05,0,1.85,-0.05,0.05,allf('strip',DGREY,skip=('-y',)))
box(-1.5,1.5,1.85,3.3,-0.08,0.08,allf('strip',BLACK))
box(-1.45,1.45,1.91,2.03,0.08,0.082,{'+z':('strip',BLACK)})                                   # ticker window (0.5.0)
text('DEPARTURES',0,3.15,0.08,0.12,WHITE)
rows=[('ALPHA','08:15','1'),('BRAVO','08:40','2'),('DELTA','09:05','3'),('ECHO','09:30','1'),('FOXTROT','10:00','4')]
for i,(d,t,g) in enumerate(rows):
    y=2.92-i*0.19
    text(d,-1.38,y,0.08,0.09,AMBER,align='l'); text(t,0.45,y,0.08,0.09,AMBER); text(g,1.2,y,0.08,0.09,AMBER)
text('DEPARTURES',0,3.15,-0.08,0.12,WHITE,face='-z')
save('CpDepartureBoard')
# baggage carousel (5 x 2 m loop, decor)
reset()
box(-2.0,2.0,0,0.45,-0.55,0.55,allf('wall5',PANEL,skip=('-y',)))
for sx in (-1,1): prism(sx*2.0,0,0.55,0.55,0,0.45,PANEL,n=16)
box(-2.0,2.0,0.45,0.5,-1.0,1.0,{'+y':('tread3',BLACK),'+z':('strip',METAL),'-z':('strip',METAL)})
for sx in (-1,1): prism(sx*2.0,0,1.0,1.0,0.45,0.5,BLACK,n=20,region='tread3')
box(-2.0,2.0,0.5,0.65,-0.45,0.45,allf('strip',METAL))
for x,z,c in ((-1.2,0.75,RED),(0.3,-0.75,(5,3)),(2.4,0.3,ACCENT)):
    box(x-0.3,x+0.3,0.5,0.75,z-0.18,z+0.18,allf('wall5',c))
save('CpCarousel')
# airport gate desk with sign
reset()
box(-1.2,1.2,0,1.05,-0.35,0.35,allf('wall5',PANEL,skip=('-y',)))
box(-1.22,1.22,1.05,1.1,-0.4,0.4,allf('strip',GREY))
box(-1.2,1.2,0.3,0.9,0.351,0.36,{'+z':('strip',ACCENT)}); text('GATE 1',0,0.6,0.36,0.22,WHITE)
box(-0.6,-0.2,1.1,1.42,-0.1,-0.06,allf('strip',DGREY)); box(0.2,0.6,1.1,1.42,-0.1,-0.06,allf('strip',DGREY))
box(-0.58,-0.22,1.13,1.4,-0.11,-0.1,{'-z':('wall5screen',BLACK)}); box(0.22,0.58,1.13,1.4,-0.11,-0.1,{'-z':('wall5screen',BLACK)})
save('CpGateDesk')
# waiting bench (3 seats)
reset()
for x in (-0.8,0.8): box(x-0.04,x+0.04,0,0.42,-0.2,0.2,allf('strip',DGREY,skip=('-y',)))
box(-1.0,1.0,0.4,0.44,-0.04,0.04,allf('strip',DGREY))
for x in (-0.66,0.0,0.66):
    box(x-0.28,x+0.28,0.44,0.48,-0.24,0.2,allf('strip',ACCENT))
    quad((x-0.28,0.48,-0.24),(x+0.28,0.48,-0.24),(x+0.28,0.9,-0.32),(x-0.28,0.9,-0.32),'strip',ACCENT); quad((x+0.28,0.48,-0.25),(x-0.28,0.48,-0.25),(x-0.28,0.9,-0.33),(x+0.28,0.9,-0.33),'strip',DGREY)
for x in (-1.0,-0.33,0.33,1.0): box(x-0.025,x+0.025,0.48,0.65,-0.2,0.15,allf('strip',METAL))
save('CpBench')
# lockers (6 doors)
reset()
box(-0.9,0.9,0,2.0,-0.25,0.25,allf('wall5',GREY,skip=('-y',)))
for i in range(3):
    x0=-0.88+i*0.59; x1=x0+0.57
    for y0,y1 in ((0.05,0.97),(1.03,1.95)):
        box(x0,x1,y0,y1,0.25,0.26,{'+z':('vent5',ACCENT) if (i+int(y0>1))%2 else ('vent5',(5,12))})
        box(x1-0.1,x1-0.06,(y0+y1)/2-0.06,(y0+y1)/2+0.06,0.26,0.28,allf('strip',METAL))
save('CpLockers')
# info desk with sign
reset()
prism(0,0,0.9,0.9,0,1.05,PANEL,n=12,rot=0.0)
prism(0,0,0.95,0.95,1.05,1.1,GREY,n=12)
pole(2.4,0.04,DGREY,foot=False)
box(-0.35,0.35,2.4,2.75,-0.04,0.04,allf('strip',ACCENT)); text('INFO',0,2.575,0.04,0.15,WHITE); text('INFO',0,2.575,-0.04,0.15,WHITE,face='-z')
save('CpInfoDesk')
# customs inspection table
reset()
for sx in (-1,1):
    for sz in (-1,1): box(sx*0.9-0.03,sx*0.9+0.03,0,0.85,sz*0.4-0.03,sz*0.4+0.03,allf('strip',METAL,skip=('-y',)))
box(-1.0,1.0,0.85,0.9,-0.45,0.45,allf('strip',METAL)); box(-1.0,1.0,0.9,0.95,-0.47,-0.45,allf('strip',METAL))
box(-0.4,0.2,0.9,1.05,-0.25,0.15,allf('wall5',(6,3)))
box(0.5,0.8,0.9,0.93,-0.1,0.1,allf('strip',DGREY))
save('CpCustomsTable')
# escalator (decor, 1.2 m wide, rises 3 m over 5.2 m)
reset()
H=3.0; Lh=5.2
for sx in (-1,1):
    x=sx*0.6
    pts=[(-3.2,0),(-2.6,0),(2.6,H),(3.2,H),(3.2,H+1.0),(2.6,H+1.0),(-2.6,1.0),(-3.2,1.0)]
    for a,b in ((0,1),(1,2),(2,3)): quad((x+sx*0.1 if False else x,pts[a][1],pts[a][0]),(x,pts[b][1],pts[b][0]),(x,pts[b][1]+0.9,pts[b][0]),(x,pts[a][1]+0.9,pts[a][0]),'plain1',GLASS) if False else None
    for (z0,y0),(z1,y1) in (((-3.2,0),(-2.6,0)),((-2.6,0),(2.6,H)),((2.6,H),(3.2,H))):
        q0=(x,y0,z0); q1=(x,y1,z1); q2=(x,y1+1.0,z1); q3=(x,y0+1.0,z0)
        quad(q0,q1,q2,q3,'plain1',GLASS); quad(q1,q0,q3,q2,'plain1',GLASS)
        quad((x-0.05,y0+1.0,z0),(x+0.05,y0+1.0,z0),(x+0.05,y1+1.0,z1),(x-0.05,y1+1.0,z1),'strip',BLACK) if False else bar((x,y0+1.0,z0),(x,y1+1.0,z1),0.05,'strip',BLACK)
        quad((x,y0-0.4,z0),(x,y1-0.4,z1),(x,y1,z1),(x,y0,z0),'wall5',PANEL); quad((x,y1-0.4,z1),(x,y0-0.4,z0),(x,y0,z0),(x,y1,z1),'wall5',PANEL)   # 0.6.1: both sides
n=20
for i in range(n):
    z0=-2.6+5.2*i/n; z1=-2.6+5.2*(i+1)/n; y0=H*i/n; y1=H*(i+1)/n
    box(-0.55,0.55,y0,y1,z0,z1,{'+y':('tread3',METAL),'+z':('strip',DGREY)})
for z0,z1,y in ((-3.2,-2.6,0),(2.6,3.2,H)): box(-0.6,0.6,y-0.02,y+0.02,z0,z1,{'+y':('tread3',METAL)})
box(-0.6,0.6,H-0.6,H,2.6,3.2,{'-y':('wall5',PANEL),'-z':('wall5',PANEL)})
save('CpEscalator')
# PA speaker mast
reset(); pole(4.5,0.06)
for a in (0,180):
    r=math.radians(a); c=math.cos(r)
    bar((0,4.2,0),(0,4.0,c*0.35),0.12,'strip',GREY); bar((0,4.0,c*0.33),(0,3.95,c*0.42),0.2,'strip',GREY)
box(-0.15,0.15,3.5,3.75,-0.08,0.08,allf('wall5',GREY))
save('CpPaMast')
# wall cable tray (2 m, at 2.4 m height, stands against a wall)
reset()
box(-1.0,1.0,2.38,2.4,0,0.3,allf('strip',METAL))
for z in (0.0,0.3): box(-1.0,1.0,2.4,2.48,z-0.01,z+0.01,allf('strip',METAL))
for x in (-0.9,0.9): box(x-0.02,x+0.02,2.3,2.38,0,0.3,allf('strip',DGREY))
for k,c in enumerate((RED,BLACK,(5,3),YELLOW,BLACK)):
    z=0.05+k*0.05; cyl_x(-1.0,1.0,2.41,z,0.018,c,n=6,caps=False)
save('CpCableTray')
# fire extinguisher cabinet (stands against a wall)
reset()
box(-0.3,0.3,0.5,1.5,0,0.25,allf('wall5',RED))
box(-0.25,0.25,0.65,1.35,0.25,0.26,{'+z':('plain1',GLASS)})
prism(0,0.12,0.09,0.09,0.7,1.2,RED,n=10); box(-0.03,0.03,1.2,1.3,0.09,0.15,allf('strip',BLACK))
text('FIRE',0,1.43,0.25,0.07,WHITE)
save('CpExtinguisher')
# first aid station
reset()
box(-0.4,0.4,0.6,1.6,0,0.3,allf('wall5',(5,0)))
box(-0.42,0.42,1.6,1.65,-0.02,0.32,allf('strip',DGREY))
box(-0.06,0.06,0.9,1.3,0.3,0.31,{'+z':('strip',GREEN)}); box(-0.2,0.2,1.04,1.16,0.3,0.31,{'+z':('strip',GREEN)})
text('FIRST AID',0,1.48,0.3,0.06,GREEN)
save('CpFirstAid')
# guard coffee machine on a small cabinet
reset()
box(-0.35,0.35,0,0.9,-0.3,0.3,allf('wall5',GREY,skip=('-y',)))
box(-0.3,0.3,0.9,1.55,-0.25,0.2,allf('wall5',BLACK))
box(-0.12,0.12,0.95,1.15,0.2,0.21,{'+z':('vent5',DGREY)}); box(-0.04,0.04,0.95,1.03,0.05,0.13,allf('strip',WHITE))
box(-0.2,0.2,1.3,1.45,0.2,0.21,{'+z':('btnRG',DECAL)})
text('COFFEE',0,1.5,0.2,0.05,WHITE)
save('CpCoffee')
# desk with monitors
reset()
for sx in (-1,1): box(sx*0.75-0.04,sx*0.75+0.04,0,0.74,-0.35,0.35,allf('strip',DGREY,skip=('-y',)))
box(-0.8,0.8,0.74,0.78,-0.4,0.4,allf('strip',GREY))
for x,a in ((-0.4,15),(0.0,0),(0.4,-15)):
    box(x-0.04,x+0.04,0.78,0.95,-0.2,-0.16,allf('strip',DGREY))
    box(x-0.2,x+0.2,0.95,1.2,-0.2,-0.17,allf('strip',BLACK)); box(x-0.18,x+0.18,0.97,1.18,-0.17,-0.168,{'+z':('wall5screen',BLACK)})
box(-0.25,0.25,0.78,0.8,0.05,0.2,allf('keypad',PANEL))
save('CpDesk')
# filing cabinets (two, 4 drawers)
reset()
for x in (-0.25,0.25):
    box(x-0.23,x+0.23,0,1.3,-0.3,0.3,allf('wall5',GREY,skip=('-y',)))
    for j in range(4):
        y=0.05+j*0.31; box(x-0.21,x+0.21,y,y+0.28,0.3,0.31,{'+z':('strip',(5,12))}); box(x-0.06,x+0.06,y+0.18,y+0.21,0.31,0.33,allf('strip',METAL))
save('CpFiling')
# wall clock (on a slim stand, face 0.5 m, real time hands)
reset()
pole(2.2,0.03,DGREY)
cyl_z(0,2.4,0.28,-0.04,0.03,BLACK,n=20); plate(ngon(0,2.4,0.25,20),0.03,0.031,WHITE,WHITE,WHITE)
for k in range(12):
    a=2*math.pi*k/12; x=0.21*math.cos(a); y=2.4+0.21*math.sin(a)
    box(x-0.012,x+0.012,y-0.012,y+0.012,0.031,0.036,{'+z':('strip',BLACK)})
save('CpClock')
reset(); box(-0.012,0.012,-0.02,0.13,0.036,0.042,allf('strip',BLACK)); save('CpClockHour')
reset(); box(-0.008,0.008,-0.02,0.2,0.042,0.048,allf('strip',BLACK)); save('CpClockMinute')
# windsock
reset(); pole(5.0,0.05,DGREY)
box(-0.05,0.05,4.75,4.85,-0.05,0.05,allf('strip',DGREY))
save('CpWindsockMast')
reset()
for i in range(5):
    x0=0.05+i*0.3; x1=x0+0.3; r0=0.3-i*0.035; r1=r0-0.035
    prism(0,0,0,0,0,0,DGREY) if False else None
    for k in range(10):
        a0=2*math.pi*k/10; a1=2*math.pi*(k+1)/10
        p=lambda x,r,a:(x,-0.3+r*math.cos(a)-0.08*i*i/4,r*math.sin(a))
        c=ORANGE if i%2==0 else WHITE
        quad(p(x0,r0,a1),p(x0,r0,a0),p(x1,r1,a0),p(x1,r1,a1),'strip',c) if False else quad(p(x0,r0,a0),p(x0,r0,a1),p(x1,r1,a1),p(x1,r1,a0),'strip',c)
        quad(p(x0,r0,a1),p(x0,r0,a0),p(x1,r1,a0),p(x1,r1,a1),'strip',c)
save('CpWindsock')

# ======================================================================== 0.5.0 the last seven
# ---- departure board ticker: one small model per character (children of the board, moved by the mod)
TICKER="WELCOME TO THE CHECKPOINT - HAVE YOUR ID READY - NO WEAPONS BEYOND THIS POINT - "
for ch in sorted(set(TICKER)-{' '}):
    reset(); text(ch,0,1.97,0.082,0.08,AMBER); save('CpGlyph%d'%ord(ch))

# ---- face scanner gate (glass flaps like the ticket gate, plus face camera screens)
reset()
for sx in (-1,1):
    cx=sx*0.62
    cab(cx-0.1,cx+0.1,1.0,-0.7,0.7,body=GREY)
    box(cx-0.04,cx+0.04,1.0,1.45,0.35,0.43,allf('strip',DGREY))                              # screen arm
    box(cx-0.13,cx+0.13,1.42,1.72,0.36,0.42,allf('strip',BLACK))                            # face screen
    box(cx-0.11,cx+0.11,1.45,1.69,0.42,0.421,{'+z':('wall5screen',BLACK)})
    box(cx-0.02,cx+0.02,1.66,1.7,0.421,0.43,allf('strip',DGREY))                             # camera
save('CpFaceCabinets')
reset()
for sx in (-1,1):
    cx=sx*0.62; box(cx-0.11,cx+0.11,1.45,1.69,0.421,0.423,{'+z':('wall5screen',GREEN)})
save('CpFaceScreenOk')

# ---- trench section (run, 2 m): the game cannot dig terrain from a building piece, so this is an above-ground
#      trench: two revetted parapets (timber + sandbags) with a duckboard walkway between them
reset()
for sz in (-1,1):
    z0,z1=(1.1,1.6) if sz>0 else (-1.6,-1.1)
    zi=z0 if sz>0 else z1                                                                   # inner face
    box(-1.0,1.0,0,1.1,z0,z1,{'+y':('concrete3',OLIVE),('-z' if sz>0 else '+z'):('truss3',(6,4)),('+z' if sz>0 else '-z'):('concrete3',OLIVE)})
    for x in (-0.9,-0.1,0.7): box(x-0.05,x+0.05,0,1.2,zi-sz*0.06,zi,allf('strip',(6,4)))   # posts
    for row in range(2):                                                                    # sandbags on top
        y0=1.1+row*0.15; off=0.25 if row else 0.0
        x=-1.0-off
        while x<0.99:
            a=max(-1.0,x); b=min(1.0,x+0.5)
            if b-a>0.05: box(a+0.01,b-0.01,y0,y0+0.14,z0+0.04,z1-0.04,allf('concrete3',TAN,skip=('-y',)))
            x+=0.5
for x in (-0.75,-0.25,0.25,0.75):                                                           # duckboards
    box(x-0.22,x+0.22,0,0.06,-0.5,0.5,{'+y':('truss3',(6,4)),'+x':('strip',(6,4)),'-x':('strip',(6,4))})
save('CpTrenchSection')

# ---- anti-tank ditch section (run, 2 m): earth berms with a V channel between them (built up above ground for the same
#      reason as the trench)
reset()
EARTH=(5,4)
for sz in (-1,1):
    zo=sz*2.4; zi=sz*0.9; zt0=sz*1.4; zt1=sz*1.8
    def Q(a,b,c,d,st=EARTH,reg='concrete3'):
        quad(a,b,c,d,reg,st)
    if sz>0:
        Q((-1,0,zi),(1,0,zi),(1,1.4,zt0),(-1,1.4,zt0)) if False else Q((1,0,zi),(-1,0,zi),(-1,1.4,zt0),(1,1.4,zt0))
        Q((-1,1.4,zt0),(-1,1.4,zt1),(1,1.4,zt1),(1,1.4,zt0)) if False else Q((1,1.4,zt0),(-1,1.4,zt0),(-1,1.4,zt1),(1,1.4,zt1))
        Q((-1,0,zo),(1,0,zo),(1,1.4,zt1),(-1,1.4,zt1))
    else:
        Q((-1,0,zi),(1,0,zi),(1,1.4,zt0),(-1,1.4,zt0))
        Q((-1,1.4,zt0),(1,1.4,zt0),(1,1.4,zt1),(-1,1.4,zt1))
        Q((1,0,zo),(-1,0,zo),(-1,1.4,zt1),(1,1.4,zt1))
    for x in (-1.0,1.0):                                                                    # end caps
        pts=[(zi,0),(zt0,1.4),(zt1,1.4),(zo,0)]
        sgn=1 if x>0 else -1
        for k in range(3):
            a=pts[0]; b=pts[k+1] if False else None
        tri((x,0,zi),(x,1.4,zt0),(x,1.4,zt1),'concrete3',(6,4)) if (x>0)==(sz>0) else tri((x,0,zi),(x,1.4,zt1),(x,1.4,zt0),'concrete3',(6,4))
        tri((x,0,zi),(x,1.4,zt1),(x,0,zo),'concrete3',(6,4)) if (x>0)==(sz>0) else tri((x,0,zi),(x,0,zo),(x,1.4,zt1),'concrete3',(6,4))
quad((1,0.0,-0.9),(-1,0.0,-0.9),(-1,0.02,0.0),(1,0.02,0.0),'concrete3',(6,4)) if False else None
box(-1.0,1.0,0,0.02,-0.9,0.9,{'+y':('concrete3',(6,4))})                                    # channel floor (muddy)
for x in (-0.6,0.6): box(x-0.03,x+0.03,0,0.9,-0.02,0.02,allf('strip',DGREY)) if False else None
save('CpDitchSection')

# ---- removable bollards (3 sockets, the bollards lift out)
reset()
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL)
for x in (-1.5,0.0,1.5):
    prism(x,0,0.17,0.17,0,0.025,DGREY,n=10); prism(x,0,0.11,0.11,0.025,0.03,BLACK,n=10)
save('CpRemovableBase')
reset()
prism(0,0,0.1,0.1,0,0.95,WHITE,n=10,top=False)
for y in (0.55,0.75): prism(0,0,0.102,0.102,y,y+0.1,RED,n=10,top=False)
prism(0,0,0.1,0.07,0.95,1.0,DGREY,n=10)
bar((-0.06,1.0,0),(-0.06,1.08,0),0.012,'strip',METAL); bar((0.06,1.0,0),(0.06,1.08,0),0.012,'strip',METAL); bar((-0.06,1.08,0),(0.06,1.08,0),0.012,'strip',METAL)
save('CpRemovableBollard')

# ---- pedestrian / bicycle swing barrier (1.6 m arm, waist height)
reset()
prism(0,0,0.06,0.06,0,1.05,DGREY,n=8); cap(0,0,0.07,1.05)
box(-0.12,0.12,0,0.02,-0.12,0.12,allf('strip',DARKS,skip=('-y',)))
box(1.65,1.72,0,0.95,-0.035,0.035,allf('strip',DGREY,skip=('-y',)))                          # rest post
box(1.62,1.75,0.7,0.95,-0.04,0.04,allf('strip',YELLOW))
save('CpPedPost')
reset()
bar((0.06,0.9,0),(1.6,0.9,0),0.025,'strip',ACCENT); bar((0.06,0.45,0),(1.6,0.45,0),0.02,'strip',ACCENT)
bar((1.6,0.43,0),(1.6,0.92,0),0.025,'strip',ACCENT)
for x in (0.5,1.0): bar((x,0.45,0),(x,0.9,0),0.012,'strip',METAL)
box(0.7,1.0,0.55,0.8,-0.012,0.012,{'+z':('strip',WHITE),'-z':('strip',WHITE)})
save('CpPedArm')

# ---- moving walkway (6 m, carries you while on)
reset()
WL=3.0
box(-0.65,0.65,0,0.1,-WL,WL,{'+y':('strip',BLACK),'+x':('strip',DGREY),'-x':('strip',DGREY)})
for sz in (-1,1):
    quad((0.65,0,sz*WL),(-0.65,0,sz*WL),(-0.65,0.1,sz*WL),(0.65,0.1,sz*WL),'strip',DGREY) if sz<0 else quad((-0.65,0,sz*WL),(0.65,0,sz*WL),(0.65,0.1,sz*WL),(-0.65,0.1,sz*WL),'strip',DGREY)
    box(-0.6,0.6,0,0.1,sz*WL-(0.0 if sz>0 else 0.5),sz*WL+(0.5 if sz>0 else 0.0),{'+y':('tread3',METAL),'+x':('strip',DGREY),'-x':('strip',DGREY),('+z' if sz>0 else '-z'):('strip',YELLOW)})
for sx in (-1,1):
    x=sx*0.7
    box(x-0.06,x+0.06,0,0.25,-WL-0.3,WL+0.3,allf('wall5',PANEL,skip=('-y',)))
    box(x-0.01,x+0.01,0.25,1.0,-WL-0.2,WL+0.2,{'+x':('plain1',GLASS),'-x':('plain1',GLASS)})
    box(x-0.04,x+0.04,1.0,1.06,-WL-0.3,WL+0.3,allf('strip',BLACK))
save('CpWalkwayBody')
reset()
for i in range(14):                                                                          # pallets; the mod slides them along +Z
    z=-WL+i*0.4
    box(-0.55,0.55,0.1,0.105,z+0.02,z+0.36,{'+y':('tread3',METAL)})
save('CpWalkwaySlats')

# ======================================================================== 0.6.0 Jacob's picks
WOOD=(5,4); WOODL=(5,11); GALV=(6,13); ORANGE2=(5,9)
def wbox(x0,x1,y0,y1,z0,z1,c=WOOD,skip=()): box(x0,x1,y0,y1,z0,z1,allf('concrete3',c,skip=skip))
# ---- chain-link fence (2 m, 2 m high, galvanised)
reset()
tube(-1.0,-0.95,0,2.0,-0.025,0.025,GALV,ends=False)
tube(-1.0,1.0,1.94,2.0,-0.02,0.02,GALV)
for j in range(9):                                                                      # diamond mesh (diagonal wires both ways)
    x=-0.95+j*0.25
    bar((x,0.05,0),(min(x+1.9,1.0),0.05+min(1.9,1.0-x),0),0.004,'strip',GALV) if False else None
for k in range(-8,9):
    x0=-0.95+k*0.22
    for sgn in (1,-1):
        a=(x0,0.05); b=(x0+sgn*1.88,1.93)
        # clip to x -0.95..1.0
        def clip(p,q):
            (x1,y1),(x2,y2)=p,q
            lo,hi=-0.95,1.0
            if (x1<lo and x2<lo) or (x1>hi and x2>hi): return None
            def at(xx): return (xx, y1+(y2-y1)*(xx-x1)/(x2-x1))
            if x1<lo: p=at(lo)
            if x1>hi: p=at(hi)
            if x2<lo: q=at(lo)
            if x2>hi: q=at(hi)
            return p,q
        c=clip(a,b)
        if c and abs(c[1][1]-c[0][1])>0.05: bar((c[0][0],c[0][1],0),(c[1][0],c[1][1],0),0.004,'strip',GALV)
tube(-1.0,1.0,0.03,0.06,-0.006,0.006,GALV)
save('PerimeterChainSection')
reset()
prism(0,0,0.045,0.045,0,2.05,GALV,n=8); prism(0,0,0.055,0.03,2.05,2.1,GALV,n=8)
box(-0.12,0.12,0,0.03,-0.12,0.12,allf('strip',DARKS,skip=('-y',)))
for y in (0.3,1.0,1.7): box(-0.06,0.06,y-0.02,y+0.02,-0.06,0.06,allf('strip',GALV))
save('PerimeterChainPost')
# ---- wooden plank fence (2 m, 1.4 m)
reset()
wbox(-1.0,-0.91,0,1.45,-0.05,0.05)
for y in (0.3,1.1): wbox(-0.91,1.0,y-0.05,y+0.05,-0.06,-0.02,WOOD)
for i in range(11):
    x=-0.9+i*0.172; wbox(x,x+0.14,0.05,1.35,-0.02,0.0,WOODL); quad((x,1.35,0.0),(x+0.14,1.35,0.0),(x+0.07,1.42,0.0),(x+0.07,1.42,0.0001),'concrete3',WOODL) if False else None
save('PerimeterWoodSection')
reset()
wbox(-0.07,0.07,0,1.5,-0.07,0.07); prism(0,0,0.075,0.0,1.5,1.6,WOOD,n=4,region='concrete3',rot=math.pi/4)
save('PerimeterWoodPost')
# ---- jersey barrier with mesh fence on top (run, 2 m)
reset()
box(-0.99,0.99,0,0.12,-0.3,0.3,allf('concrete3',CONC,skip=('-y',)))
for sz in (-1,1):
    quad((-0.99,0.12,sz*0.3),(0.99,0.12,sz*0.3),(0.99,0.3,sz*0.2),(-0.99,0.3,sz*0.2),'concrete3',CONC) if sz>0 else quad((0.99,0.12,-0.3),(-0.99,0.12,-0.3),(-0.99,0.3,-0.2),(0.99,0.3,-0.2),'concrete3',CONC)
    quad((-0.99,0.3,sz*0.2),(0.99,0.3,sz*0.2),(0.99,0.81,sz*0.09),(-0.99,0.81,sz*0.09),'concrete3',CONC) if sz>0 else quad((0.99,0.3,-0.2),(-0.99,0.3,-0.2),(-0.99,0.81,-0.09),(0.99,0.81,-0.09),'concrete3',CONC)
box(-0.99,0.99,0.81,0.83,-0.09,0.09,{'+y':('concrete3',CONC)})
for x in (-0.9,0.9): tube(x-0.025,x+0.025,0.83,2.4,-0.025,0.025,DARKS,ends=True)
tube(-0.99,0.99,2.35,2.4,-0.02,0.02,DARKS)
infill(-0.9,0.9,0.83,0.9,0.9,2.35,0.1,bw=0.008)
save('CpJerseyFenceSection')

# ---- wooden ranch gate (3.6 m, 5 bars + brace), posts at +-1.9
reset()
for sx in (-1,1): wbox(sx*1.9-0.1,sx*1.9+0.1,0,1.6,-0.1,0.1); prism(sx*1.9,0,0.105,0.0,1.6,1.7,WOOD,n=4,region='concrete3',rot=math.pi/4)
save('CpRanchPosts')
reset()
for x in (0.0,3.55): wbox(x,x+0.1,0.15,1.35,-0.04,0.04,WOODL)
for j in range(5): y=0.25+j*0.26; wbox(0.1,3.55,y-0.05,y+0.05,-0.035,0.035,WOODL)
bar((0.12,0.2,0.045),(3.5,1.32,0.045),0.035,'concrete3',WOODL); bar((0.12,1.32,0.045),(1.7,0.75,0.045),0.03,'concrete3',WOODL)
for y in (0.35,1.2): box(-0.05,0.25,y-0.03,y+0.03,-0.045,0.045,allf('strip',DARKS))
save('CpRanchLeaf')
# ---- chain-link walk gate (1.5 m)
reset()
for sx in (-1,1): prism(sx*0.82,0,0.05,0.05,0,2.1,GALV,n=8); box(sx*0.82-0.12,sx*0.82+0.12,0,0.03,-0.12,0.12,allf('strip',DARKS,skip=('-y',)))
save('CpChainGatePosts')
reset()
for x in (0.03,1.47): bar((x,0.08,0),(x,1.95,0),0.022,'strip',GALV)
for y in (0.08,1.0,1.95): bar((0.03,y,0),(1.47,y,0),0.02,'strip',GALV)
for k in range(-7,8):
    x0=0.05+k*0.2
    for sgn in (1,-1):
        p=(x0,0.1); q=(x0+sgn*1.83,1.93)
        lo,hi=0.05,1.45
        (x1,y1),(x2,y2)=p,q
        def at(xx): return (xx,y1+(y2-y1)*(xx-x1)/(x2-x1))
        if (x1<lo and x2<lo) or (x1>hi and x2>hi): continue
        a=p if lo<=x1<=hi else at(lo if x1<lo else hi); b=q if lo<=x2<=hi else at(lo if x2<lo else hi)
        if abs(b[1]-a[1])>0.05: bar((a[0],a[1],0),(b[0],b[1],0),0.004,'strip',GALV)
box(1.38,1.5,0.95,1.1,-0.05,0.05,allf('strip',DARKS))
save('CpChainGateLeaf')
# ---- ornamental iron double gate (3.6 m), stone pillars
reset()
for sx in (-1,1):
    box(sx*2.0-0.22,sx*2.0+0.22,0,2.3,-0.22,0.22,allf('concrete3',CONC_L,skip=('-y',)))
    box(sx*2.0-0.27,sx*2.0+0.27,2.3,2.4,-0.27,0.27,allf('concrete3',CONC))
    prism(sx*2.0,0,0.12,0.12,2.4,2.5,CONC,n=8,region='concrete3'); prism(sx*2.0,0,0.15,0.0,2.5,2.62,DGREY,n=8)
save('CpOrnPosts')
reset()
for x in (0.02,1.74): bar((x,0.1,0),(x,2.0,0),0.025,'strip',BLACK)
for y in (0.1,0.45,1.75): bar((0.02,y,0),(1.76,y,0),0.02,'strip',BLACK)
for i in range(12):
    x=0.16+i*0.13; h=2.05+0.25*math.sin(math.pi*(i+0.5)/12)
    bar((x,0.1,0),(x,h,0),0.011,'strip',BLACK)
    prism(x,0,0.025,0.0,h,h+0.08,AMBER,n=4) if False else (box(x-0.02,x+0.02,h,h+0.03,-0.02,0.02,allf('strip',AMBER)),bar((x,h+0.03,0),(x,h+0.1,0),0.008,'strip',AMBER))
for i in range(5):                                                                      # scroll rings
    cx=0.25+i*0.33
    for k in range(10):
        a0=2*math.pi*k/10; a1=2*math.pi*(k+1)/10
        bar((cx+0.13*math.cos(a0),1.1+0.13*math.sin(a0),0),(cx+0.13*math.cos(a1),1.1+0.13*math.sin(a1),0),0.009,'strip',BLACK)
box(1.62,1.76,1.0,1.2,-0.04,0.04,allf('strip',AMBER))
save('CpOrnLeaf')
# ---- bi-folding gate (4.8 m opening, 4 leaves of 1.2 m)
reset()
for sx in (-1,1): box(sx*2.48-0.08,sx*2.48+0.08,0,2.2,-0.08,0.08,allf('strip',DGREY,skip=('-y',))); box(sx*2.48-0.18,sx*2.48+0.18,0,0.03,-0.18,0.18,allf('strip',DARKS,skip=('-y',)))
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-2.4,2.4,0,0.015,-0.05,0.05,f)
save('CpBifoldPosts')
def bifold_leaf(name):
    reset()
    for x in (0.0,1.16): tube(x+0.01,x+0.05,0.06,2.0,-0.025,0.025,DARKS)
    box(0.01,1.2,1.92,2.0,-0.03,0.03,allf('strip',ACCENT)); tube(0.01,1.2,0.06,0.12,-0.025,0.025)
    infill(0.05,1.16,0.12,0.3,0.3,1.92,0.12)
    box(0.0,0.05,0.0,0.06,-0.02,0.02,allf('strip',METAL))
    save(name)
bifold_leaf('CpBifoldA'); bifold_leaf('CpBifoldB')

# ---- watchtower (4.5 m platform, ladder, roof)
reset()
for sx in (-1,1):
    for sz in (-1,1): bar((sx*1.3,0,sz*1.3),(sx*1.0,4.5,sz*1.0),0.07,'concrete3',WOOD)
for y0,y1 in ((0.3,2.4),(2.4,4.4)):
    for sx in (-1,1):
        w0=1.3-0.3*y0/4.5; w1=1.3-0.3*y1/4.5
        bar((sx*w0,y0,-w0),(sx*w1,y1,w1),0.03,'concrete3',WOOD); bar((-w0,y0,sx*w0),(w1,y1,sx*w1),0.03,'concrete3',WOOD)
box(-1.25,1.25,4.5,4.62,-1.25,1.25,{'+y':('truss3',WOODL),'-y':('concrete3',WOOD),'+x':('concrete3',WOOD),'-x':('concrete3',WOOD),'+z':('concrete3',WOOD),'-z':('concrete3',WOOD)})
for sx in (-1,1):
    for sz in (-1,1): box(sx*1.2-0.05,sx*1.2+0.05,4.62,6.6,sz*1.2-0.05,sz*1.2+0.05,allf('concrete3',WOOD))
for side in range(4):
    for y,h in ((4.62,0.6),):
        if side==0: wbox(-1.25,1.25,y,y+h+0.4,1.2,1.25,WOODL)
        if side==1: wbox(-1.25,1.25,y,y+h+0.4,-1.25,-1.2,WOODL)
        if side==2: wbox(1.2,1.25,y,y+h+0.4,-1.25,1.25,WOODL)
        if side==3: wbox(-1.25,-1.2,y,y+h+0.4,-1.25,0.35,WOODL)                          # gap for the ladder
prism(0,0,1.9,0.0,6.6,7.4,(5,12),n=4,rot=math.pi/4); prism(0,0,1.9,1.9,6.5,6.6,(5,12),n=4,rot=math.pi/4,top=False)
for z in (0.45,0.95): bar((-1.7,0,z),(-1.25,4.62,z),0.025,'strip',DGREY)                 # ladder
for j in range(15):
    y=0.3*(j+1); x=-1.7+0.45*y/4.62; bar((x,y,0.45),(x,y,0.95),0.015,'strip',METAL)
save('CpWatchtower')
# ---- searchlight tower (6 m lattice, platform, sweeping searchlight)
reset()
for sx in (-1,1):
    for sz in (-1,1): bar((sx*0.6,0,sz*0.6),(sx*0.35,5.6,sz*0.35),0.035,'strip',DGREY)
for j in range(5):
    y0=j*1.12; y1=y0+1.12; w0=0.6-0.25*y0/5.6; w1=0.6-0.25*y1/5.6
    for sx in (-1,1): bar((sx*w0,y0,-w0),(sx*w1,y1,w1),0.014,'strip',METAL); bar((-w0,y0,sx*w0),(w1,y1,sx*w1),0.014,'strip',METAL)
box(-0.7,0.7,5.6,5.7,-0.7,0.7,allf('tread3',METAL))
for sx in (-1,1): box(-0.7,0.7,5.7,6.6,sx*0.7-0.015,sx*0.7+0.015,{'+z':('vent5',DGREY),'-z':('vent5',DGREY)}) if False else bar((-0.7,6.6,sx*0.7),(0.7,6.6,sx*0.7),0.02,'strip',YELLOW)
for sx in (-1,1):
    for sz in (-1,1): bar((sx*0.7,5.7,sz*0.7),(sx*0.7,6.6,sz*0.7),0.02,'strip',YELLOW)
box(-0.1,0.1,5.7,6.0,-0.1,0.1,allf('strip',DGREY))
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-0.75,0.75,0,0.05,-0.75,0.75,f)
save('CpSearchTower')
reset()
box(-0.05,0.05,0,0.25,-0.05,0.05,allf('strip',DGREY))
for sx in (-1,1): box(sx*0.32-0.03,sx*0.32+0.03,0.15,0.55,-0.04,0.04,allf('strip',DGREY))
box(-0.32,0.32,0.14,0.18,-0.04,0.04,allf('strip',DGREY))
cyl_z(0,0.42,0.27,-0.35,0.25,DGREY,n=16,caps=False); plate(ngon(0,0.42,0.27,16),-0.37,-0.35,DGREY,DGREY,DGREY)
plate(ngon(0,0.42,0.25,16),0.24,0.25,GLASS,GLASS,DGREY)
save('CpSearchHead')
reset(); plate(ngon(0,0.42,0.24,16),0.25,0.26,WHITE,WHITE,WHITE); save('CpSearchGlow')

# ---- generator (diesel set on skid) and fuel tank
reset()
f=allf('strip',DARKS,skip=('-y',)); box(-1.2,1.2,0,0.12,-0.55,0.55,f)
box(-1.15,1.15,0.12,1.3,-0.5,0.5,{'+y':('wall5',YELLOW),'+x':('vent5',YELLOW),'-x':('vent5',YELLOW),'+z':('vpanel5',YELLOW),'-z':('vpanel5',YELLOW)})
box(0.75,1.05,0.5,1.0,0.5,0.52,{'+z':('btnRG',PANEL)})
prism(-0.7,0.2,0.07,0.07,1.3,1.75,DGREY,n=8); prism(-0.7,0.2,0.09,0.09,1.75,1.8,BLACK,n=8)
text('POWER',0,1.15,0.501,0.09,BLACK)
save('CpGenerator')
reset(); box(0.78,0.86,0.85,0.93,0.52,0.53,{'+z':('strip',GREEN)}); save('CpGeneratorLamp')
reset()
for x in (-1.0,1.0): box(x-0.12,x+0.12,0,0.55,-0.6,0.6,allf('strip',DGREY,skip=('-y',)))
cyl_x(-1.6,1.6,1.2,0,0.75,(5,3),n=16)   # 0.6.1: with outward end caps (the old end discs faced inwards = see-through)
box(-0.2,0.2,1.95,2.05,-0.2,0.2,allf('strip',DGREY))
for x in (-1.0,1.0): box(x-0.03,x+0.03,0.5,1.95,0.74,0.77,allf('strip',DGREY)) if False else None
text('DIESEL',0,1.2,0.751,0.18,WHITE)
save('CpFuelTank')
# ---- crates, pallets, ammo crates
reset()
for (x,y,z,s) in ((-0.45,0,0,0.8),(0.45,0,0.05,0.8),(0.0,0.8,0.0,0.8)):
    h=s/2
    wbox(x-h,x+h,y,y+s,z-h,z+h,WOODL)
    for sx in (-1,1):
        box(x-h-0.005,x+h+0.005,y+0.02,y+0.1,z+sx*h-0.005 if False else z-h-0.005,z+h+0.005,allf('concrete3',WOOD,skip=('+y','-y')))
        box(x-h-0.005,x+h+0.005,y+s-0.1,y+s-0.02,z-h-0.005,z+h+0.005,allf('concrete3',WOOD,skip=('+y','-y')))
save('CpCrates')
reset()
for j in range(6):
    y=j*0.15
    for z in (-0.5,0.0,0.5): wbox(-0.6,0.6,y,y+0.1,z-0.05,z+0.05,WOOD)
    for i in range(5): x=-0.55+i*0.275; wbox(x-0.05,x+0.05,y+0.1,y+0.15,-0.6,0.6,WOODL)
save('CpPallets')
reset()
for (x,y,z) in ((-0.35,0,0),(0.35,0,0),(-0.35,0.32,0),(0.35,0.32,0),(0.0,0.64,0)):
    box(x-0.33,x+0.33,y,y+0.3,z-0.2,z+0.2,allf('wall5',(5,3)))
    for sx in (-1,1): box(x+sx*0.33-0.02 if sx>0 else x-0.35,x+0.35 if sx>0 else x-0.31,y+0.12,y+0.18,z-0.08,z+0.08,allf('strip',DGREY))
    text('AMMO',x,y+0.15,z+0.2,0.07,YELLOW)
save('CpAmmoCrates')
# ---- radio station (desk with radio sets), antenna mast, satellite dish
reset()
for sx in (-1,1): box(sx*0.75-0.04,sx*0.75+0.04,0,0.75,-0.35,0.35,allf('strip',DGREY,skip=('-y',)))
box(-0.8,0.8,0.75,0.8,-0.4,0.4,allf('strip',(5,3)))
box(-0.7,0.1,0.8,1.2,-0.3,0.1,allf('wall5',(6,4)))
for i in range(4): box(-0.65+i*0.18,-0.53+i*0.18,0.95,1.05,0.1,0.11,{'+z':('btnRG',DECAL)})
box(0.25,0.7,0.8,1.0,-0.3,0.0,allf('wall5',(6,4))); box(0.3,0.65,0.85,0.95,0.0,0.01,{'+z':('slots',DECAL)})
bar((0.6,1.0,-0.25),(0.6,1.9,-0.25),0.008,'strip',BLACK)
box(0.3,0.45,0.8,0.85,0.1,0.25,allf('strip',BLACK)); bar((0.37,0.85,0.17),(0.2,1.0,0.25),0.01,'strip',BLACK)
save('CpRadioStation')
reset(); box(-0.65,0.05,1.1,1.15,0.1,0.111,{'+z':('strip',GREEN)}); save('CpRadioLamp')
reset()
prism(0,0,0.08,0.04,0,10.0,DGREY,n=6)
for y in (3.0,6.0,9.0): bar((-0.5,y,0),(0.5,y,0),0.015,'strip',METAL); bar((0,y,-0.5),(0,y,0.5),0.015,'strip',METAL)
for k in range(3):
    a=2*math.pi*k/3+0.3; bar((0,8.0,0),(3.0*math.cos(a),0.02,-3.0*math.sin(a)),0.006,'strip',METAL)
    box(3.0*math.cos(a)-0.1,3.0*math.cos(a)+0.1,0,0.06,-3.0*math.sin(a)-0.1,-3.0*math.sin(a)+0.1,allf('strip',CONC))
box(-0.4,0.4,0,0.2,-0.4,0.4,allf('concrete3',CONC,skip=('-y',)))
prism(0,0,0.06,0.06,10.0,10.15,RED,n=6)
save('CpAntennaMast')
reset()
box(-0.3,0.3,0,0.2,-0.3,0.3,allf('concrete3',CONC,skip=('-y',))); prism(0,0,0.06,0.06,0.2,1.3,DGREY,n=8)
N=12
for i in range(N):                                                                       # dish facing up-front (tilted 40 deg)
    for j in range(4):
        def D(i,j):
            a=2*math.pi*i/N; r=0.9*j/4; d=0.25*(r/0.9)**2
            x=r*math.cos(a); y=r*math.sin(a); z=d
            t=math.radians(50)
            return (x,1.4+y*math.cos(t)+(-z)*math.sin(t)*-1 if False else 1.4+y*math.sin(t)+z*math.cos(t)*0+(-z)*0,0)
        pass
def dishpt(a,r):
    t=math.radians(40); d=0.22*(r/0.9)**2
    x=r*math.cos(a); y=r*math.sin(a); z=d
    return (x,1.45+y*math.cos(t)+z*math.sin(t),-y*math.sin(t)+z*math.cos(t))
for i in range(N):
    a0=2*math.pi*i/N; a1=2*math.pi*(i+1)/N
    for j in range(4):
        r0=0.9*j/4; r1=0.9*(j+1)/4
        q=[dishpt(a0,r0),dishpt(a1,r0),dishpt(a1,r1),dishpt(a0,r1)]
        if j==0: tri(q[0],q[2],q[3],'strip',WHITE); tri(q[0],q[3],q[2],'strip',GREY)
        else: quad(q[0],q[1],q[2],q[3],'strip',WHITE); quad(q[1],q[0],q[3],q[2],'strip',GREY)
f0=dishpt(0,0); bar((0,1.3,0),f0,0.05,'strip',DGREY)
tip=(0,1.45+0.75*math.sin(math.radians(40)),0.75*math.cos(math.radians(40)))
for a in (0,2.1,4.2): bar(dishpt(a,0.85),tip,0.012,'strip',DGREY)
box(tip[0]-0.06,tip[0]+0.06,tip[1]-0.06,tip[1]+0.06,tip[2]-0.06,tip[2]+0.06,allf('strip',DGREY))
save('CpSatDish')
# ---- helipad marking (12 m) and runway edge light
reset()
for i in range(32):
    a0=2*math.pi*i/32; a1=2*math.pi*(i+1)/32
    for r0,r1,c in ((0,5.4,(5,12)),(5.4,6.0,YELLOW)):
        p=lambda r,a:(r*math.cos(a),0.035 if c==YELLOW else 0.03,-r*math.sin(a))
        if r0==0: tri((0,0.03,0),p(r1,a0),p(r1,a1),'strip',c)
        else: quad(p(r0,a0),p(r1,a0),p(r1,a1),p(r0,a1),'strip',c)
for x0,x1,z0,z1 in ((-1.6,-1.0,-2.2,2.2),(1.0,1.6,-2.2,2.2),(-1.0,1.0,-0.3,0.3)):
    box(x0,x1,0.03,0.04,z0,z1,{'+y':('strip',WHITE)})
save('CpHelipad')
reset()
prism(0,0,0.08,0.08,0,0.05,DGREY,n=8); prism(0,0,0.025,0.025,0.05,0.3,DGREY,n=6)
prism(0,0,0.07,0.07,0.3,0.34,DGREY,n=8)
save('CpRunwayLight')
reset(); prism(0,0,0.06,0.04,0.34,0.44,AMBER,n=8); save('CpRunwayGlow')
reset(); prism(0,0,0.06,0.04,0.34,0.44,(5,13),n=8); save('CpRunwayLens')

# ---- road: traffic barrel, delineator post, bollard chain (run), ticket barrier, mirror, floodlight trailer, hydrant
reset()
prism(0,0,0.32,0.32,0,0.05,BLACK,n=12)
for j in range(5):
    y=0.05+j*0.17; prism(0,0,0.29,0.28,y,y+0.17,ORANGE2 if j%2==0 else WHITE,n=12,top=(j==4))
save('CpBarrel')
reset()
prism(0,0,0.06,0.06,0,0.03,BLACK,n=8); prism(0,0,0.04,0.035,0.03,1.0,WHITE,n=8)
box(-0.042,0.042,0.75,0.9,0.03,0.042,{'+z':('strip',RED)}); box(-0.042,0.042,0.75,0.9,-0.042,-0.03,{'-z':('strip',RED)})
save('CpDelineator')
reset()
prism(-1.0,0,0.08,0.08,0,0.75,DGREY,n=8); prism(-1.0,0,0.09,0.09,0.55,0.6,YELLOW,n=8,top=False); prism(-1.0,0,0.08,0.05,0.75,0.8,DGREY,n=8)
for i in range(10):
    x0=-0.92+i*0.192; x1=x0+0.192
    y=lambda x:0.65-0.25*(1-((x)/0.92)**2)
    bar((x0,y(x0),0),(x1,y(x1),0),0.012,'strip',(5,1) if i%2==0 else YELLOW)
save('CpBchainSection')
reset()
box(-0.55,-0.15,0,0.95,-0.25,0.25,allf('wall5',AMBER,skip=('-y',)))
stripes_y(-0.56,-0.14,0.1,0.5,-0.251,0.251,0.1,BLACK,AMBER)
box(-0.55,-0.15,0.95,1.0,-0.26,0.26,allf('strip',BLACK))
box(-0.6,-0.1,0.0,0.03,-0.3,0.3,allf('strip',DARKS,skip=('-y',)))
box(-0.45,-0.25,0.85,0.98,0.251,0.26,{'+z':('btnRG',DECAL)})
box(5.15,5.25,0,0.85,-0.05,0.05,allf('strip',DGREY,skip=('-y',))); box(5.1,5.3,0.8,0.9,-0.08,0.08,allf('strip',BLACK))
box(-0.42,-0.08,0,1.35,1.0,1.4,allf('wall5',ACCENT,skip=('-y',)))                        # ticket dispenser kiosk (driver side)
box(-0.38,-0.12,0.9,1.25,1.4,1.41,{'+z':('wall5screen',BLACK)}) if False else box(-0.43,-0.42,0.9,1.25,1.05,1.35,{'-x':('wall5screen',BLACK)})
box(-0.44,-0.42,0.65,0.8,1.12,1.28,{'-x':('slots',DECAL)})
box(-0.44,-0.42,1.28,1.32,1.05,1.35,{'-x':('strip',BLACK)})
text('TICKET',-0.25,1.3,1.4,0.06,WHITE)
save('CpTicketBarrier')
reset()
prism(0,0,0.04,0.04,0,2.6,DGREY,n=8); box(-0.12,0.12,0,0.03,-0.12,0.12,allf('strip',DARKS,skip=('-y',)))
cyl_z(0,2.95,0.42,0.0,0.06,ORANGE2,n=20,caps=False)
plate(ngon(0,2.95,0.42,20),-0.02,0.0,ORANGE2,ORANGE2,ORANGE2)
plate(ngon(0,2.95,0.38,20),0.06,0.07,(6,13),DGREY,DGREY)
save('CpTrafficMirror')
reset()
box(-1.4,1.4,0.35,0.55,-0.6,0.6,allf('wall5',YELLOW,skip=()))
for x in (-0.4,0.4): cyl_x(-0.8 if False else x-0.1,x+0.1,0.3,0,0.3,BLACK,n=10) if False else None
for sz in (-1,1): cyl_x(-0.15,0.15,0.3,sz*0.65,0.28,BLACK,n=12)
bar((1.4,0.45,0),(2.2,0.3,0),0.04,'strip',DGREY); box(2.15,2.3,0,0.35,-0.05,0.05,allf('strip',DGREY))
box(-1.3,0.2,0.55,1.3,-0.5,0.5,allf('vent5',YELLOW))
prism(0.7,0,0.09,0.07,0.55,5.5,DGREY,n=8)
box(0.2,1.2,5.5,5.6,-0.06,0.06,allf('strip',DGREY))
for x in (0.25,0.7,1.15):
    for y in (5.65,):
        box(x-0.2,x+0.2,y,y+0.32,-0.05,0.12,allf('strip',DGREY))
for sx in (-1,1): bar((sx*1.3,0.4,sx*0.5),(sx*2.0,0.0,sx*0.8),0.03,'strip',DGREY)
save('CpFloodTrailer')
reset()
for x in (0.25,0.7,1.15): box(x-0.18,x+0.18,5.67,5.95,0.12,0.125,{'+z':('strip',WHITE)})
save('CpFloodTrailerGlow')
reset()
prism(0,0,0.16,0.16,0,0.05,RED,n=10); prism(0,0,0.12,0.12,0.05,0.65,RED,n=10)
prism(0,0,0.14,0.14,0.65,0.7,RED,n=10); prism(0,0,0.12,0.0,0.7,0.82,RED,n=10)
for a in (0,math.pi): cyl_x(0.1 if a==0 else -0.2,0.2 if a==0 else -0.1,0.45,0,0.06,RED,n=8)
cyl_z(0,0.45,0.07,0.1,0.2,RED,n=8)
prism(0,0,0.03,0.03,0.82,0.88,DGREY,n=5)
save('CpHydrant')

# ---- airport / metro: platform screen doors, validator, trolleys, vending, bins, platform edge (run), phone, dome
reset()
for x0,x1 in ((-2.0,-0.95),(0.95,2.0)):
    box(x0,x1,0.05,2.15,-0.015,0.015,allf('plain1',GLASS,skip=('+y','-y')))
for x in (-2.0,-0.95,0.95,2.0): box(x-0.04,x+0.04,0,2.2,-0.05,0.05,allf('strip',DGREY))
box(-2.04,2.04,2.2,2.6,-0.12,0.12,allf('wall5',PANEL)); box(-2.05,2.05,2.3,2.4,-0.13,0.13,allf('strip',ACCENT,skip=('+y','-y')))
box(-0.6,0.6,2.27,2.43,0.13,0.135,{'+z':('wall5screen',BLACK)})
f=allf('strip',DARKS,skip=('-y',)); f['+y']=('tread3',METAL); box(-2.0,2.0,0,0.02,-0.1,0.1,f)
save('CpScreenFrame')
for nm,x0,x1 in (('CpScreenDoorL',-0.95,0.0),('CpScreenDoorR',0.0,0.95)):
    reset()
    box(x0,x1,0.03,2.15,-0.06,-0.035,{'+z':('plain1',GLASS),'-z':('plain1',GLASS)})
    for x in (x0,x1): box(x-0.025 if x==x0 else x-0.03,x+0.03 if x==x0 else x+0.025,0.03,2.15,-0.07,-0.025,allf('strip',DGREY))
    box(x0,x1,0.03,0.12,-0.07,-0.025,allf('strip',DGREY)); box(x0,x1,1.0,1.06,-0.075,-0.02,allf('strip',YELLOW))
    save(nm)
reset()
prism(0,0,0.06,0.06,0,1.0,DGREY,n=8); box(-0.14,0.14,0,0.02,-0.14,0.14,allf('strip',DARKS,skip=('-y',)))
box(-0.12,0.12,1.0,1.35,-0.08,0.1,allf('wall5',YELLOW))
box(-0.09,0.09,1.18,1.31,0.1,0.101,{'+z':('wall5screen',BLACK)}); box(-0.07,0.07,1.04,1.12,0.1,0.11,{'+z':('btnRG',DECAL)})
save('CpValidator')
reset()
for k in range(3):
    z=k*0.28
    for sx in (-1,1):
        bar((sx*0.3,0.12,z-0.4),(sx*0.3,0.12,z+0.35),0.015,'strip',METAL); bar((sx*0.3,0.12,z-0.4),(sx*0.28,1.0,z-0.5),0.015,'strip',METAL)
    bar((-0.3,1.0,z-0.5),(0.3,1.0,z-0.5),0.02,'strip',RED)
    box(-0.28,0.28,0.25,0.28,z-0.35,z+0.3,allf('strip',METAL)); box(-0.28,0.28,0.12,0.4,z-0.42,z-0.38,allf('strip',METAL))
    for sx in (-1,1):
        for zz in (z-0.35,z+0.3): cyl_x(sx*0.3-0.02,sx*0.3+0.02,0.07,zz,0.07,BLACK,n=8)
save('CpTrolleys')
reset()
box(-0.5,0.5,0,1.9,-0.4,0.4,allf('wall5',RED,skip=('-y',)))
box(-0.42,0.15,0.5,1.8,0.4,0.41,{'+z':('plain1',GLASS)})
for j in range(5):
    y=0.6+j*0.24
    for i in range(4): box(-0.38+i*0.13,-0.29+i*0.13,y,y+0.14,0.3,0.4,allf('strip',(5,3) if (i+j)%3==0 else YELLOW if (i+j)%3==1 else (5,7)))
box(0.22,0.44,1.2,1.6,0.4,0.42,{'+z':('keypad',PANEL)}); box(0.25,0.4,0.85,0.95,0.4,0.42,{'+z':('slots',DECAL)})
box(-0.42,0.15,0.15,0.4,0.4,0.42,{'+z':('strip',BLACK)})
text('DRINKS',0,1.85,0.4,0.05,WHITE) if False else None
save('CpVending')
reset()
for x,c in ((-0.35,(5,3)),(0.35,(5,7))):
    prism(x,0,0.25,0.27,0,0.9,c,n=10,top=False); prism(x,0,0.29,0.29,0.9,0.98,DGREY,n=10)
    prism(x,0,0.12,0.12,0.98,0.99,BLACK,n=10)
save('CpBins')
reset()
box(-1.0,1.0,0,0.035,-0.5,-0.35,{'+y':('strip',WHITE)})
box(-1.0,1.0,0,0.03,-0.35,0.5,{'+y':('strip',(5,12))})
box(-1.0,1.0,0,0.035,-0.25,0.05,{'+y':('strip',YELLOW)})
for i in range(16):
    for j in range(3):
        x=-0.94+i*0.125; z=-0.2+j*0.1
        prism(x,z,0.025,0.02,0.035,0.05,YELLOW,n=4)
save('CpPlatformSection')
reset()
box(-0.18,0.18,0,1.9,-0.12,0.12,allf('wall5',YELLOW,skip=('-y',)))
box(-0.15,0.15,1.15,1.6,0.12,0.13,{'+z':('keypad',PANEL)})
box(-0.08,0.08,1.62,1.72,0.12,0.135,allf('strip',RED))
text('SOS',0,1.82,0.12,0.09,RED)
save('CpSosPhone')
reset()
prism(0,0,0.05,0.05,0,2.8,DGREY,n=8); box(-0.12,0.12,0,0.03,-0.12,0.12,allf('strip',DARKS,skip=('-y',)))
bar((0,2.8,0),(0,2.95,0.35),0.03,'strip',DGREY)
box(-0.14,0.14,2.92,2.98,0.21,0.49,allf('strip',WHITE))
for i in range(10):
    a0=2*math.pi*i/10; a1=2*math.pi*(i+1)/10
    for j in range(3):
        def H(a,k):
            ph=math.pi/2*k/3; return (0.12*math.cos(ph)*math.cos(a),2.92-0.12*math.sin(ph),0.35+0.12*math.cos(ph)*math.sin(a))
        quad(H(a1,j),H(a1,j+1),H(a0,j+1),H(a0,j),'plain1',(6,15))   # 0.6.1: outward (was inside-out)
save('CpDome')
reset(); box(-0.02,0.02,2.94,2.96,0.48,0.5,allf('strip',RED)); save('CpDomeLed')

# ---- portable toilet (door opens), intercom post, concrete blocks
reset()
box(-0.6,0.6,0,0.12,-0.6,0.6,allf('strip',DGREY,skip=('-y',)))
box(-0.58,0.58,0.12,2.2,-0.58,-0.54,allf('vpanel5',(5,7)))
for sx in (-1,1): box(sx*0.58-0.04 if sx>0 else -0.58,0.58 if sx>0 else -0.54,0.12,2.2,-0.58,0.58,allf('vpanel5',(5,7)))
box(-0.58,-0.42,0.12,2.2,0.54,0.58,allf('vpanel5',(5,7))); box(0.42,0.58,0.12,2.2,0.54,0.58,allf('vpanel5',(5,7)))
box(-0.58,0.58,2.05,2.2,0.54,0.58,allf('vpanel5',(5,7)))
box(-0.63,0.63,2.2,2.35,-0.63,0.63,allf('strip',WHITE))
box(-0.2,0.2,0.12,0.5,-0.54,-0.2,allf('strip',WHITE))
save('CpToiletBody')
reset()
box(0,0.84,0.12,2.05,-0.02,0.02,allf('vpanel5',(5,7)))
box(0.68,0.78,1.0,1.15,0.02,0.05,allf('strip',RED))
box(0.25,0.6,1.6,1.8,0.02,0.025,{'+z':('strip',WHITE)})
save('CpToiletDoor')
reset()
box(-0.14,0.14,0,1.3,-0.14,0.14,allf('wall5',DGREY,skip=('-y',)))
box(-0.18,0.18,1.3,1.38,-0.18,0.18,allf('strip',BLACK))
box(-0.12,0.12,0.95,1.2,0.14,0.15,{'+z':('vent5',BLACK)})
box(-0.05,0.05,0.8,0.9,0.14,0.16,allf('strip',(5,3)))
box(-0.04,0.04,1.22,1.27,0.14,0.16,allf('strip',BLACK))
save('CpIntercom')
reset()
def lego(x,y,z,l=1.6):
    box(x-l/2,x+l/2,y,y+0.8,z-0.4,z+0.4,allf('concrete3',CONC,skip=()))
    for i in range(int(l/0.4)):
        cx=x-l/2+0.2+i*0.4
        for cz in (z-0.2,z+0.2): prism(cx,cz,0.12,0.12,y+0.8,y+0.88,CONC,n=6,region="concrete3")
lego(-0.8,0,0); lego(0.8,0,0); lego(0.0,0.8,0)
save('CpConcreteBlocks')

# ======================================================================== 0.6.1: end posts for runs whose sections carry
# their post at the -X end only (the run tool places one of these at the open end of a run, so nothing hangs in the air)
reset()                                                     # bollard (same as the one in CpBchainSection, at the origin)
prism(0,0,0.08,0.08,0,0.75,DGREY,n=8); prism(0,0,0.09,0.09,0.55,0.6,YELLOW,n=8,top=False); prism(0,0,0.08,0.05,0.75,0.8,DGREY,n=8)
save('CpBchainPost')
reset()                                                     # minefield tape stake
box(-0.02,0.02,0,1.0,-0.02,0.02,allf('strip',DARKS,skip=('-y',)))
save('CpTapePost')
reset()                                                     # steel plate wall post + foot
box(-0.04,0.04,0,2.55,-0.08,0.08,allf('strip',DARKS,skip=('-y',)))
box(-0.17,0.17,0,0.03,-0.3,0.3,allf('strip',DARKS,skip=('-y',)))
save('CpSteelPost')
reset()                                                     # glass wall frame post
box(-0.025,0.025,0,2.5,-0.04,0.04,allf('strip',DGREY))
save('CpGlassPost')
