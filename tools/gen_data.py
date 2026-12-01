"""Writes Perimeter's descriptors (from the Elevators call station template format), colliders, menu.json, mod.json."""
import json, os, copy
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.normpath(os.path.join(HERE,'..','pkg','EdenMods','mods','perimeter'))
D=ROOT+'/data/descriptors'; M=ROOT+'/data/models'
os.makedirs(D, exist_ok=True)
os.makedirs(M, exist_ok=True)
os.makedirs(ROOT+'/sounds', exist_ok=True)
VER="0.6.2"
def jhash(s):
    h=0
    for ch in s: h=(31*h+ord(ch)) & 0xFFFFFFFF
    return h-(1<<32) if h>=1<<31 else h
def puid(base): return jhash(base.replace('_','-').replace(' ','-')+' FBX')
TPL=json.load(open(os.path.join(HERE,'descriptor-template.json')))
def part(model,act=0,nocol=True,ox=0.0,oy=0.0,oz=0.0,ay=0.0):
    return {"PartUid":puid(model),"CustomBehaviourId":35,"ActivationMode":act,"AngleX":0.0,"AngleY":ay,"AngleZ":0.0,
            "OffsetX":ox,"OffsetY":oy,"OffsetZ":oz,"Scale":1.0,"NoColliders":nocol,"Parameters":[]}
def desc(fname,name,text,main,children=(),size=0.25,price=60,hidden=False):
    d=copy.deepcopy(TPL)
    d['Name']=name; d['Description']=text
    m=dict(main); m['ActivationMode']=1
    if children: m['Childrens']=list(children)
    d['Main']=m; d['ElementSize']=size; d['Price']=price; d['Hidden']=hidden
    d['DefaultAngleAdd']=90.0; d['PositionOnGrid']=True; d['AngleOnGrid']=True; d['PlaceOnGround']=True
    json.dump(d,open(f'{D}/{fname}.json','w'),indent=2)
TXT={
 'fence-section':"Perimeter fence section, 2 m. Placed like conveyors: click a start point, then an end point. A straight run of sections is built between them with posts at the ends and corners. Keep clicking to continue the run around corners; the other mouse button finishes it.",
 'fence-post':"Perimeter fence end post. The fence tool places these automatically at the ends of a run; you can also place one by hand.",
 'fence-corner':"Perimeter fence corner post. The fence tool places these automatically where a run turns; you can also place one by hand.",
 'gate-walk':"Perimeter walk-through gate, 2.5 m wide. Use it to open or close it. Snaps into a fence line when placed close to one.",
 'gate-double':"Perimeter double gate for vehicles, 6.4 m wide. Use it to swing both leaves open or closed. Snaps into a fence line when placed close to one.",
 'gate-sliding':"Perimeter sliding gate, 5 m opening. Use it to slide the gate open or closed along its track (the track needs about 5.5 m of free space on its left side). Snaps into a fence line when placed close to one.",
}
desc('fence-section','Fence Section',TXT['fence-section'],part('PerimeterFenceSection',nocol=False),size=0.22,price=40)
desc('fence-post','Fence End Post',TXT['fence-post'],part('PerimeterEndPost',nocol=False),size=0.25,price=20)
desc('fence-corner','Fence Corner Post',TXT['fence-corner'],part('PerimeterCornerPost',nocol=False),size=0.25,price=20)
desc('gate-walk','Walk Gate',TXT['gate-walk'],part('PerimeterWalkFrame'),[part('PerimeterWalkLeaf',nocol=False,ox=-1.17)],size=0.25,price=80)
desc('gate-double','Vehicle Double Gate',TXT['gate-double'],part('PerimeterDoubleFrame'),
     [part('PerimeterDoubleLeaf',nocol=False,ox=-2.96),part('PerimeterDoubleLeaf',nocol=False,ox=2.96,ay=180.0)],size=0.30,price=200)
desc('gate-sliding','Sliding Gate',TXT['gate-sliding'],part('PerimeterSlideFrame'),[part('PerimeterSlideLeaf',nocol=False,oz=0.25)],size=0.30,price=180)
# hidden preview for the fence tool: 32 sections (main + 31 children) + 2 posts, all without colliders; laid out by the mod
kids=[part('PerimeterFenceSection') for _ in range(31)]+[part('PerimeterEndPost'),part('PerimeterEndPost')]
desc('fence-preview','Fence Preview',"Preview used by the Perimeter fence tool (not buildable).",part('PerimeterFenceSection'),kids,size=0.22,price=0,hidden=True)

# ---------------------------------------------------------------- 0.2.0 fence types: <fam>-section, <fam>-post, <fam>-preview
FAMS=[
 # fam, model stem, section name, post name, height text, section like, scale, post like, scale, collider heights
 ('tall','Tall','Tall Fence Section','Tall Fence Post','3 m welded-mesh security fence','#107|#416466924',1,'#416466924|#107',1,(0.9,2.2)),
 ('wall','Wall','Concrete Wall Section','Concrete Wall Pillar','2.4 m precast concrete wall','#-626366293|#108',4,'#-626366293|#108',2,(0.6,1.8)),
 ('plinth','Plinth','Concrete Base Fence Section','Concrete Base Fence Post','low concrete base with a 1.3 m steel bar fence on top','#108|#109|#110',1.5,'#108|#109|#110',1,(0.4,1.4)),
 ('barbed','Barbed','Barbed Wire Fence Section','Barbed Wire Strainer Post','1.5 m fence of four barbed wire strands on steel T-posts','#416466924|#107',1,'#416466924|#107',0.5,(0.9,)),
 ('razor','Razor','Razor Wire Fence Section','Razor Wire Fence Post','2.2 m mesh fence topped with a concertina razor wire coil','#107|#416466924',1.5,'#107|#416466924',0.5,(0.9,2.2)),
 ('rail','Rail','Low Rail Fence Section','Low Rail Fence Post','1 m two-rail fence for paths and edges','#416466924|#107',0.5,'#416466924|#107',0.5,(0.7,)),
 ('chain','Chain','Chain-Link Fence Section','Chain-Link Fence Post','2 m galvanised chain-link fence','#416466924|#107',1,'#416466924|#107',0.5,(0.9,1.7)),
 ('wood','Wood','Wooden Fence Section','Wooden Fence Post','1.4 m wooden plank fence','#416466924|#107',1,'#416466924|#107',0.5,(0.7,)),
]
FTXT={}
for fam,stem,sn,pn,what,sl,ss,pl,ps,hs in FAMS:
    FTXT[fam+'-section']=f"{sn.replace(' Section','')}: {what}, 2 m per section. Placed like conveyors: click a start point, then an end point; a straight run is built with posts at the ends and corners. Keep clicking to continue around corners; the other mouse button finishes the run. Hold Shift while deconstructing to remove the whole run of this fence type."
    FTXT[fam+'-post']=f"{pn}. The fence tool places these automatically at the ends and corners of a {sn.replace(' Section','').lower()} run; you can also place one by hand."
    desc(fam+'-section',sn,FTXT[fam+'-section'],part(f'Perimeter{stem}Section',nocol=False),size=0.22,price=40)
    desc(fam+'-post',pn,FTXT[fam+'-post'],part(f'Perimeter{stem}Post',nocol=False),size=0.25,price=20)
    kids=[part(f'Perimeter{stem}Section') for _ in range(31)]+[part(f'Perimeter{stem}Post'),part(f'Perimeter{stem}Post')]
    desc(fam+'-preview',sn.replace('Section','Preview'),"Preview used by the Perimeter fence tool (not buildable).",part(f'Perimeter{stem}Section'),kids,size=0.22,price=0,hidden=True)

# colliders: points (model local) that become the game's collision / pick spheres
C={'PerimeterFenceSection':[(-0.5,0.9,0),(0.5,0.9,0)],
   'PerimeterEndPost':[(0,0.9,0)],'PerimeterCornerPost':[(0,0.9,0)],
   'PerimeterWalkLeaf':[(1.3,0.9,0),(2.0,0.9,0)],
   'PerimeterDoubleLeaf':[(1.0,0.9,0),(2.0,0.9,0)],
   'PerimeterSlideLeaf':[(x,0.9,0) for x in (-2,-1,0,1,2)]}
for fam,stem,sn,pn,what,sl,ss,pl,ps,hs in FAMS:
    C[f'Perimeter{stem}Section']=[(x,h,0) for h in hs for x in (-0.5,0.5)]
    C[f'Perimeter{stem}Post']=[(0,h,0) for h in hs]
for k,v in C.items():
    open(f'{M}/{k}.colliders','w').write(''.join(f'{x} {y} {z}\n' for x,y,z in v))

FENTRIES=[]
for fam,stem,sn,pn,what,sl,ss,pl,ps,hs in FAMS:
    e={"piece":f"mod:{fam}-section","name":sn,"like":sl,"description":FTXT[fam+'-section']}
    if ss!=1: e["costScale"]=ss
    FENTRIES.append(e)
    e={"piece":f"mod:{fam}-post","name":pn,"like":pl,"description":FTXT[fam+'-post']}
    if ps!=1: e["costScale"]=ps
    FENTRIES.append(e)
menu={"_comment":"Perimeter: fences and gates (exterior). Costs are copied from the game's own fence / roof fence pieces: Fence Section = Fence 02 (#416466924, falls back to Fence 01 #107); posts = half of Fence 02 (min 1 of each); Walk Gate = Fence 01 (#107); Vehicle Double Gate = Roof Fence (#108) x3; Sliding Gate = Roof Fence (#108) x2.5. 0.2.0 types: Tall = Fence 01 (#107), post Fence 02; Concrete Wall = Living Compartment Wall (#-626366293) x4, pillar x2; Concrete Base = Roof Fence x1.5, post x1; Barbed = Fence 02, post x0.5; Razor = Fence 01 x1.5, post x0.5; Low Rail = Fence 02 x0.5, post x0.5.",
 "categories":[{"category":"Fences & Gates","insertBefore":"Blocks","entries":[
  {"piece":"mod:fence-section","name":"Fence Section","like":"#416466924|#107","description":TXT['fence-section']},
  {"piece":"mod:fence-post","name":"Fence End Post","like":"#416466924|#107","costScale":0.5,"description":TXT['fence-post']},
  {"piece":"mod:fence-corner","name":"Fence Corner Post","like":"#416466924|#107","costScale":0.5,"description":TXT['fence-corner']},
  {"piece":"mod:gate-walk","name":"Walk Gate","like":"#107|#416466924","description":TXT['gate-walk']},
  {"piece":"mod:gate-double","name":"Vehicle Double Gate","like":"#108|#109|#110|#107","costScale":3,"description":TXT['gate-double']},
  {"piece":"mod:gate-sliding","name":"Sliding Gate","like":"#108|#109|#110|#107","costScale":2.5,"description":TXT['gate-sliding']}]+FENTRIES}]}
json.dump(menu,open(ROOT+'/data/menu.json','w'),indent=2)
mod={"id":"perimeter","name":"Perimeter","version":VER,"author":"Jacob Rasmussen","loaderApi":2,"minLoaderVersion":"0.7.2",
 "description":"Fences and gates for outdoor bases: fence sections placed like conveyors (click start, click end) with automatic end and corner posts, nine fence types, seven gates and a large Checkpoint pack (ticket gates, turnstiles, scanners, airlock, vault and roller doors, boom barriers, bollards, road blocker, lights, cameras, sirens, radar, control panels, signs, military pieces, airport and office props), plus ladders, floor beams, extra fences and railings and large editable signs. In its own Perimeter tab of the build menu. Code in perimeter.jar (needs Eden Mod Loader 0.7.2+).",
 "gameBuild":["be41d0ea44900656b1d3a60fe7a11c987a99dfae6a1a53f04749ef7200669d46"],
 "singleplayerOnly":True,"entrypoint":"edenmod.mods.perimeter.PerimeterMod",
 "data":{"models":["data/models"],"descriptors":["data/descriptors"],"menu":["data/menu.json"]}}
json.dump(mod,open(ROOT+'/mod.json','w'),indent=2)
for b in ['PerimeterFenceSection','PerimeterEndPost','PerimeterCornerPost','PerimeterWalkFrame','PerimeterWalkLeaf','PerimeterDoubleFrame','PerimeterDoubleLeaf','PerimeterSlideFrame','PerimeterSlideLeaf']:
    print(b,puid(b))

# ======================================================================== 0.3.0 checkpoint pack
def light(ox,oy,oz,ax=180.0):
    """the game's own light part (uid 32, behaviour 9), lit while its parent (our piece) is on"""
    return {"PartUid":32,"CustomBehaviourId":0,"ActivationMode":0,"AngleX":ax,"AngleY":0.0,"AngleZ":0.0,
            "OffsetX":ox,"OffsetY":oy,"OffsetZ":oz,"Scale":1.0,"NoColliders":True,"Parameters":[]}
def kid(model,ox=0.0,oy=0.0,oz=0.0,ay=0.0,ax=0.0,nocol=True,az=0.0):
    k=part(model,nocol=nocol,ox=ox,oy=oy,oz=oz,ay=ay); k['AngleX']=ax; k['AngleZ']=az; return k
EP='#1320362470'; IDOOR='#-1113691844'; F2='#416466924'; WALL='#-626366293'; RF='#108'; P25='#67581667'; STAIRS='#106'; LAMP='#131'
CP=[]   # (section, file, name, text, main, kids, like, scale, size)
def cp(section,role,name,text,main,kids=(),like=EP,scale=1,size=0.25):
    CP.append((section,'cp-'+role,name,text,main,list(kids),like,scale,size))
A='Checkpoint: Access'; Rd='Checkpoint: Road'; B='Checkpoint: Barriers & Props'; L='Checkpoint: Lights & Control'
U=" Use it to open / close; it can also be linked to a Control Panel."
cp(A,'flapgate','Ticket Gate (Flaps)',"Metro-style ticket gate: two glass flaps slide back into the cabinets."+U+" Closes again by itself after 4 s.",part('CpFlapCabinets'),
   [kid('CpFlap',ox=-0.52),kid('CpFlap',ox=0.52,ay=180.0)],EP,2)
cp(A,'paddlegate','Ticket Gate (Paddles)',"Tall glass paddle gate: the paddles swing away from you."+U+" Closes again by itself after 4 s.",part('CpPaddleCabinets'),
   [kid('CpPaddle',ox=-0.57),kid('CpPaddle',ox=0.57,ay=180.0)],EP,2)
cp(A,'tripod','Tripod Turnstile',"Waist-high tripod turnstile. Use it: the arms turn a third and you can walk through for a moment.",part('CpTripodBody'),
   [kid('CpTripodArms',ox=-0.40,oy=0.92,az=-135.0)],IDOOR,2)
cp(A,'fullturnstile','Full-Height Turnstile',"Full-height rotor turnstile. Use it: the rotor turns a third and lets you through for a moment.",part('CpFullFrame'),
   [kid('CpFullRotor')],IDOOR,3,0.3)
cp(A,'detector','Metal Detector Arch',"Walk-through metal detector: beeps and flashes red when someone walks through.",part('CpDetectorArch'),
   [kid('CpDetectorLamp',oy=2.45)],EP,3)
cp(Rd,'boom','Boom Barrier',"Boom gate with a 5 m striped arm that lifts up."+U,part('CpBoomHousing',nocol=False),
   [kid('CpBoomArm',ox=-0.10,oy=0.92,nocol=False)],IDOOR,2,0.3)
cp(Rd,'swingbarrier','Swing Barrier',"Pedestrian / vehicle pipe barrier that swings open away from you (4 m)."+U,part('CpSwingPost',nocol=False),
   [kid('CpSwingArm',ox=0.08,oy=0.85,nocol=False)],IDOOR,1,0.3)
cp(Rd,'crashbeam','Crash Beam Barrier',"Heavy crash beam between two posts that rises to let traffic through (4.4 m)."+U,part('CpCrashFrame',nocol=False),
   [kid('CpCrashBeam',nocol=False)],IDOOR,3,0.3)
cp(Rd,'bollards','Rising Bollards',"Three hydraulic bollards that sink into the road when opened. People can walk between them."+U,part('CpBollardBase'),
   [kid('CpBollard',ox=x,nocol=False) for x in (-1.2,0.0,1.2)],IDOOR,3,0.3)
cp(Rd,'blocker','Road Blocker',"Wedge road blocker: a 3.4 m steel plate that rises out of the road; lowered it lies flush."+U,part('CpBlockerBase'),
   [kid('CpBlockerPlate',oz=-0.9,nocol=False)],IDOOR,4,0.3)
cp(Rd,'spikestrip','Spike Strip',"Tyre spike strip on a reel: use it to roll the strip out across the lane (2.4 m) or back in. Decorative (vehicles are not damaged)."+U,part('CpSpikeReel'),
   [kid('CpSpikeStrip',ox=2.4)],F2,2)
cp(L,'trafficlight','Traffic Light',"Red / green signal. It follows the nearest gate or barrier within 15 m (green = open). With none nearby, use it to switch colour.",part('CpTrafficLight',nocol=False),
   [kid('CpLensRed',oy=3.08,oz=0.125),kid('CpLensGreen',oy=2.62,oz=0.125)],EP,1)
cp(L,'streetlamp','Street Lamp',"6 m street lamp that really lights the area. Use it to switch it on / off.",part('CpStreetLamp',nocol=False),
   [kid('CpLampGlow',oy=5.94),light(1.3,5.9,0.0)],LAMP,1)
cp(L,'bollardlamp','Bollard Lamp',"Knee-high path light. Use it to switch it on / off.",part('CpBollardLamp',nocol=False),
   [kid('CpBollardGlow',oy=0.86),light(0.0,1.0,0.0,0.0)],EP,1)
cp(L,'floodlight','Floodlight Mast',"6 m mast with two floodlights. Use it to switch it on / off.",part('CpFloodMast',nocol=False),
   [kid('CpFloodGlow'),light(-0.45,6.3,0.35,135.0),light(0.45,6.3,0.35,135.0)],EP,2)
cp(L,'camera','CCTV Camera',"Security camera on a pole. Use it to switch it on: it sweeps left and right and its red light is on.",part('CpCameraPole',nocol=False),
   [kid('CpCameraHead',oy=3.2,oz=0.0),kid('CpCameraLed',oy=3.1,oz=-0.40)],EP,1)
cp(L,'beacon','Warning Beacon',"Rotating amber warning beacon on a post. Use it to switch it on / off.",part('CpBeacon',nocol=False),
   [kid('CpBeaconMirror'),kid('CpBeaconGlow'),light(0.0,2.4,0.0,0.0)],EP,1)
cp(L,'panel','Control Panel',"Opens / closes gates and barriers from a distance. Use: the linked pieces open (or close if all are open). The first use links the nearest gate / barrier within 30 m. Shift + use: pairing mode for 30 s - use other gates, barriers, lights or cameras to link / unlink them, then Shift + use the panel again.",part('CpPanel',nocol=False),[],EP,1)
cp(L,'cardreader','Card Reader',"Card reader / keypad stand. Works exactly like the Control Panel (use = open / close the linked pieces, Shift + use = pairing).",part('CpCardReader',nocol=False),[],EP,1)
cp(B,'sawhorse','Sawhorse Barricade',"Striped sawhorse barricade (1.6 m).",part('CpSawhorse',nocol=False),[],F2,1)
cp(B,'roadblock','Roadblock',"Concrete roadblock with a striped board and amber lamps (2 m).",part('CpRoadblock',nocol=False),[],WALL,4)
cp(B,'hedgehog','Czech Hedgehog',"Steel anti-tank obstacle made of three crossed beams.",part('CpHedgehog',nocol=False),[],STAIRS,1)
cp(B,'cone','Traffic Cone',"Traffic cone. You and vehicles can pass it.",part('CpCone'),[],F2,0.5)
cp(B,'booth','Guard Booth',"Glazed guard booth (2.2 x 2 m) with a counter, monitor and an open door.",part('CpBooth'),[],P25,2,0.3)
cp(B,'heightbar','Vehicle Height Bar',"Height limit bar (6.4 m wide, 4.4 m clear) with warning flaps.",part('CpHeightBar',nocol=False),[],RF,2,0.3)
cp(B,'container','Container Barrier',"Shipping container used as a wall (6.1 m).",part('CpContainer',nocol=False),[],RF,4,0.3)
cp(B,'queuepost','Queue Barrier',"Two queue posts with a belt (2 m).",part('CpQueuePost',nocol=False),[],F2,1)
cp(B,'planter','Concrete Planter',"Concrete planter that doubles as a vehicle barrier.",part('CpPlanter',nocol=False),[],WALL,3)
cp(B,'flagpole','Flagpole',"8 m flagpole with a flag in your building colour.",part('CpFlagpole',nocol=False),[kid('CpFlag',oy=6.9)],F2,1)

# ======================================================================== 0.4.0 checkpoint pack, stage 2
DOOR='#-1600691755'; CACHE='#-1425270761'
M_='Checkpoint: Military'; I_='Checkpoint: Interior & Decor'; S_='Checkpoint: Signs & Markings'
cp(A,'shutter','Roller Shutter Door',"Steel roller shutter for a 4 m wide, 3.5 m high opening: it rolls up into its box."+U,part('CpShutterFrame',nocol=False),
   [kid('CpShutterCurtain',oy=3.5,nocol=False)],IDOOR,3,0.3)
cp(A,'revolving','Revolving Door',"Glass revolving door. Use it: the wings turn a quarter and you can walk through for a moment.",part('CpRevolvingDrum'),
   [kid('CpRevolvingWings')],IDOOR,3,0.3)
cp(A,'airlock','Security Airlock',"Glazed security airlock with two sliding doors - only one of them is ever open. Use it to switch which door is open (green lamp = open)."+" It can also be linked to a Control Panel.",part('CpAirlockBody'),
   [kid('CpAirlockDoorA',oz=1.3),kid('CpAirlockDoorB',oz=-1.3),kid('CpAirlockLampA',ox=-0.3,oy=2.3,oz=1.38),kid('CpAirlockLampRedA',ox=0.3,oy=2.3,oz=1.38),
    kid('CpAirlockLampB',ox=-0.3,oy=2.3,oz=-1.46),kid('CpAirlockLampRedB',ox=0.3,oy=2.3,oz=-1.46)],IDOOR,4,0.3)
cp(A,'vault','Vault Door',"Bank vault door in a 4 m concrete wall: the 2.4 m round steel door swings slowly open."+U,part('CpVaultFrame',nocol=False),
   [kid('CpVaultDoor',ox=-1.25,oy=1.25,nocol=False)],CACHE,2,0.3)
cp(A,'prisondoor','Prison Bar Door',"Sliding cell door with a fixed bar section (2.7 m)."+U,part('CpPrisonFrame'),
   [kid('CpPrisonDoor',oz=-0.07)],IDOOR,2)
cp(A,'xray','X-Ray Baggage Scanner',"Baggage X-ray scanner with roller conveyors and an operator monitor. Use it to switch it on: the monitor lights up and a suitcase rides through.",part('CpXrayBody'),
   [kid('CpXrayScreen'),kid('CpXrayBag',ox=-1.5)],EP,4)
cp(A,'bodyscanner','Body Scanner',"Walk-in body scanner: beeps and flashes red when someone walks through.",part('CpBodyScanner'),[kid('CpBodyLamp')],EP,3)
cp(A,'glasscounter','Security Glass Counter',"Glazed counter with speaking grilles and pass trays (2 m).",part('CpGlassCounter',nocol=False),[],RF,2)
cp(A,'hatch','Inspection Hatch',"Floor inspection hatch (1 m). Use it to open / close the lid.",part('CpHatchFrame'),[kid('CpHatchLid',oz=-0.5)],DOOR,1)
cp(Rd,'weighbridge','Truck Weighbridge',"3 x 8 m weighbridge with ramps and a display post. Vehicles drive over it (no collision).",part('CpWeighbridge'),[],P25,3,0.3)
cp(Rd,'underscanner','Under-Vehicle Scanner',"Drive-over under-vehicle scanner with two marker posts (no collision on the ramp).",part('CpUnderScanner'),[],EP,2)
cp(Rd,'bollardfixed','Fixed Bollard',"Single steel bollard.",part('CpBollardFixed',nocol=False),[],F2,1)
cp(Rd,'tyrestack','Tyre Stack Barricade',"Barricade of stacked old tyres.",part('CpTyreStack',nocol=False),[],F2,1)
cp(Rd,'carwash','Car Wash Gate',"Car wash arch. Use it to switch it on: the brushes spin. Vehicles drive through.",part('CpCarWashFrame',nocol=False),
   [kid('CpCarWashBrush',ox=-1.4),kid('CpCarWashBrush',ox=1.4)],IDOOR,3,0.3)
cp(Rd,'tollbooth','Toll Booth',"Toll booth on an island under an 8 m two-lane canopy.",part('CpTollBooth',nocol=False),[],P25,3,0.3)
cp(Rd,'parkingmachine','Parking Pay Machine',"Parking pay station with a P sign.",part('CpParkingMachine',nocol=False),[],EP,1)
cp(S_,'signstop','STOP Sign',"STOP sign.",part('CpSignStop',nocol=False),[],F2,1)
cp(S_,'signnoentry','No Entry Sign',"No entry sign.",part('CpSignNoEntry',nocol=False),[],F2,1)
cp(S_,'signstaff','Staff Only Sign',"STAFF ONLY sign.",part('CpSignStaff',nocol=False),[],F2,1)
cp(S_,'signheight','Height Limit Sign',"Height limit sign (4.4 m).",part('CpSignHeight',nocol=False),[],F2,1)
cp(S_,'signweight','Weight Limit Sign',"Weight limit sign (20 t).",part('CpSignWeight',nocol=False),[],F2,1)
cp(S_,'signmines','Minefield Sign',"MINES / DANGER warning sign.",part('CpSignMines',nocol=False),[],F2,1)
cp(S_,'floorarrow','Floor Arrow',"Yellow floor arrow marking (flat, walk / drive over it).",part('CpFloorArrow'),[],WALL,0.5)
cp(M_,'bunker','Armored Bunker',"Concrete checkpoint bunker (3 x 3 m) with firing slits and a door opening at the back.",part('CpBunker'),[],WALL,10,0.3)
cp(M_,'mgnest','Sandbag Nest',"Ring of sandbags with an empty tripod mount (decor), open to the front.",part('CpMgNest'),[],WALL,4,0.3)
cp(M_,'camonet','Camouflage Net',"4 x 4 m camouflage net on a frame.",part('CpCamoNet'),[],F2,2,0.3)
cp(M_,'cpcontainer','Checkpoint Container',"Container office with two windows and a door opening at the back (6.1 m).",part('CpCpContainer'),[],RF,4,0.3)
cp(M_,'radar','Radar Mast',"7 m lattice mast with a radar antenna. Use it to switch it on: the antenna turns.",part('CpRadarMast',nocol=False),[kid('CpRadarDish')],EP,3,0.3)
cp(L,'siren','Siren',"Air-raid style siren on a mast. Use it to switch it on: it wails and its red lamp turns (it can be linked to a Control Panel).",part('CpSirenMast',nocol=False),
   [kid('CpSirenGlow'),kid('CpSirenMirror'),light(0.0,4.1,0.0,0.0)],EP,2)
cp(L,'handscanner','Hand Scanner',"Hand / fingerprint scanner stand. Works like the Control Panel (use = open / close the linked pieces, Shift + use = pairing).",part('CpHandScanner',nocol=False),[],EP,1)
cp(I_,'ticketmachine','Ticket Machine',"Metro / airport ticket machine.",part('CpTicketMachine',nocol=False),[],EP,2)
cp(I_,'departureboard','Departure Board',"Free-standing 3 m departure board.",part('CpDepartureBoard',nocol=False),[],EP,2,0.3)
cp(I_,'carousel','Baggage Carousel',"5 m baggage carousel with a few suitcases (decor).",part('CpCarousel',nocol=False),[],IDOOR,2,0.3)
cp(I_,'gatedesk','Gate Desk',"Airport gate desk with two monitors.",part('CpGateDesk',nocol=False),[],EP,1)
cp(I_,'bench','Waiting Bench',"Row of three waiting seats.",part('CpBench',nocol=False),[],F2,1)
cp(I_,'lockers','Lockers',"Bank of six lockers.",part('CpLockers',nocol=False),[],DOOR,2)
cp(I_,'infodesk','Info Desk',"Round information desk with an INFO sign.",part('CpInfoDesk',nocol=False),[],WALL,2)
cp(I_,'customs','Customs Table',"Stainless customs inspection table.",part('CpCustomsTable',nocol=False),[],F2,2)
cp(I_,'escalator','Escalator',"Escalator, 3 m rise (decor - it does not carry you).",part('CpEscalator'),[],STAIRS,2,0.3)
cp(I_,'pamast','PA Speaker Mast',"Mast with two loudspeaker horns.",part('CpPaMast',nocol=False),[],EP,1)
cp(I_,'cabletray','Cable Tray',"2 m wall cable tray at 2.4 m height - place it against a wall.",part('CpCableTray'),[],EP,0.5)
cp(I_,'extinguisher','Fire Extinguisher Cabinet',"Fire extinguisher cabinet - place it against a wall.",part('CpExtinguisher'),[],F2,0.5)
cp(I_,'firstaid','First Aid Station',"First aid cabinet - place it against a wall.",part('CpFirstAid'),[],F2,0.5)
cp(I_,'coffee','Coffee Machine',"The guards' coffee machine.",part('CpCoffee',nocol=False),[],EP,1)
cp(I_,'desk','Desk with Monitors',"Guard desk with three monitors and a keyboard.",part('CpDesk',nocol=False),[],EP,1)
cp(I_,'filing','Filing Cabinets',"Two four-drawer filing cabinets.",part('CpFiling',nocol=False),[],F2,1)
cp(I_,'clock','Clock',"Station clock on a stand - shows the real time of your PC.",part('CpClock'),[kid('CpClockHour',oy=2.4),kid('CpClockMinute',oy=2.4)],F2,0.5)
cp(B,'windsock','Windsock',"5 m mast with a windsock that swings in the wind.",part('CpWindsockMast',nocol=False),[kid('CpWindsock',oy=4.8)],F2,1)

# ======================================================================== 0.5.0 the last seven
TICKER="WELCOME TO THE CHECKPOINT - HAVE YOUR ID READY - NO WEAPONS BEYOND THIS POINT - "
TADV=0.08/7*6; TL=len(TICKER)*TADV
tick=[kid('CpGlyph%d'%ord(ch),ox=round(-TL/2+i*TADV+TADV/2,4)) for i,ch in enumerate(TICKER) if ch!=' ']
for e in CP:
    if e[1]=='cp-departureboard':
        CP[CP.index(e)]=(e[0],e[1],e[2],"Free-standing 3 m departure board with a scrolling news ticker.",e[4],tick,e[6],e[7],e[8]); break
cp(A,'facegate','Face Scanner Gate',"Gate with face recognition screens: the glass flaps slide open and the screens turn green."+U+" Closes again by itself after 4 s.",part('CpFaceCabinets'),
   [kid('CpFlap',ox=-0.52),kid('CpFlap',ox=0.52,ay=180.0),kid('CpFaceScreenOk')],EP,3)
cp(Rd,'removablebollards','Removable Bollards',"Three bollards in floor sockets. Use: they are lifted out (the sockets stay) - use again to put them back."+U,part('CpRemovableBase'),
   [kid('CpRemovableBollard',ox=x,nocol=False) for x in (-1.5,0.0,1.5)],IDOOR,2,0.3)
cp(Rd,'pedbarrier','Pedestrian / Bike Swing Barrier',"Waist-high swing barrier for a footpath or cycle path (1.6 m arm): it swings away from you."+U,part('CpPedPost'),
   [kid('CpPedArm',ox=0.06)],IDOOR,1)
cp(I_,'walkway','Moving Walkway',"6 m moving walkway. Use it to switch it on: it carries you along (in the direction of the yellow-edged exit, the piece's front) while you stand on it.",part('CpWalkwayBody'),
   [kid('CpWalkwaySlats')],IDOOR,3,0.3)
# ======================================================================== 0.6.0 Jacob's picks
F_='Fences & Gates'
cp(F_,'ranchgate','Wooden Ranch Gate',"3.6 m five-bar timber farm gate between two posts: it swings away from you."+U,part('CpRanchPosts',nocol=False),
   [kid('CpRanchLeaf',ox=-1.8,nocol=False)],F2,2,0.3)
cp(F_,'chaingate','Chain-Link Gate',"1.5 m chain-link walk gate (matches the chain-link fence): it swings away from you."+U,part('CpChainGatePosts',nocol=False),
   [kid('CpChainGateLeaf',ox=-0.75,nocol=False)],'#107|#416466924',1)
cp(F_,'orngate','Ornamental Iron Gate',"3.6 m wrought-iron double gate with spear tops and gold finials between stone pillars: the leaves swing away from you."+U,part('CpOrnPosts',nocol=False),
   [kid('CpOrnLeaf',ox=-1.78,nocol=False),kid('CpOrnLeaf',ox=1.78,ay=180.0,nocol=False)],'#108|#109|#110|#107',3,0.3)
cp(F_,'bifold','Bi-Folding Gate',"4.8 m bi-folding speed gate: each side folds in two towards the front."+U,part('CpBifoldPosts',nocol=False),
   [kid('CpBifoldA',ox=-2.4,nocol=False),kid('CpBifoldB',ox=-1.2,nocol=False),kid('CpBifoldA',ox=2.4,ay=180.0,nocol=False),kid('CpBifoldB',ox=1.2,ay=180.0,nocol=False)],'#108|#109|#110|#107',3,0.3)
cp(M_,'watchtower','Watchtower',"Timber watchtower: 4.5 m platform with railings, a roof and a ladder (decorative ladder - build stairs or use a jetpack to get up).",part('CpWatchtower',nocol=False),[],STAIRS,3,0.3)
cp(L,'searchtower','Searchlight Tower',"6 m lattice tower with a searchlight. Use it to switch it on: it lights up and sweeps left and right.",part('CpSearchTower',nocol=False),
   [kid('CpSearchHead',oy=6.0),kid('CpSearchGlow',oy=6.0),light(0.0,6.5,1.0,120.0)],LAMP,3,0.3)
cp(M_,'generator','Generator',"Diesel generator on a skid. Use it to switch it on / off (green running lamp). Decorative: it does not produce power.",part('CpGenerator',nocol=False),[kid('CpGeneratorLamp')],EP,3)
cp(M_,'fueltank','Fuel Tank',"3.2 m diesel tank on saddles.",part('CpFuelTank',nocol=False),[],RF,2,0.3)
cp(M_,'crates','Wooden Crates',"Stack of three wooden supply crates.",part('CpCrates',nocol=False),[],F2,1)
cp(M_,'pallets','Pallet Stack',"Stack of six wooden pallets.",part('CpPallets',nocol=False),[],F2,0.5)
cp(M_,'ammocrates','Ammo Crates',"Stack of olive ammo boxes.",part('CpAmmoCrates',nocol=False),[],F2,1)
cp(M_,'radiostation','Radio Station',"Field radio desk with radio sets and a handset. Use it to switch it on / off.",part('CpRadioStation',nocol=False),[kid('CpRadioLamp')],EP,2)
cp(M_,'antennamast','Antenna Mast',"10 m guyed antenna mast with a red top light.",part('CpAntennaMast',nocol=False),[],F2,2,0.3)
cp(M_,'satdish','Satellite Dish',"1.8 m satellite dish on a concrete block.",part('CpSatDish',nocol=False),[],EP,2)
cp(M_,'helipad','Helipad Marking',"12 m helipad: dark pad with a yellow ring and a white H (flat, walk / drive over it).",part('CpHelipad'),[],WALL,1,0.3)
cp(L,'runwaylight','Runway Edge Light',"Small runway / helipad edge light. Use it to switch it on / off (it really lights).",part('CpRunwayLight'),
   [kid('CpRunwayLens'),kid('CpRunwayGlow'),light(0.0,0.6,0.0,0.0)],LAMP,0.5)
cp(Rd,'barrel','Traffic Barrel',"Orange / white traffic barrel.",part('CpBarrel',nocol=False),[],F2,0.5)
cp(Rd,'delineator','Delineator Post',"Flexible white delineator post with red reflectors (you and vehicles can pass it).",part('CpDelineator'),[],F2,0.5)
cp(Rd,'ticketbarrier','Ticket Barrier',"Parking barrier with a ticket dispenser on the driver side: the 5 m arm lifts and closes again by itself after 8 s."+U,part('CpTicketBarrier',nocol=False),
   [kid('CpBoomArm',ox=-0.10,oy=0.92,nocol=False)],IDOOR,2,0.3)
cp(Rd,'trafficmirror','Traffic Mirror',"Convex traffic mirror on a 3 m pole.",part('CpTrafficMirror',nocol=False),[],F2,1)
cp(L,'floodtrailer','Mobile Floodlight Trailer',"Towable light tower: generator trailer with a 5.5 m mast and three lamps. Use it to switch it on / off (it really lights).",part('CpFloodTrailer',nocol=False),
   [kid('CpFloodTrailerGlow'),light(0.7,5.8,0.6,135.0)],EP,3,0.3)
cp(Rd,'hydrant','Fire Hydrant',"Red fire hydrant.",part('CpHydrant',nocol=False),[],F2,1)
cp(A,'screendoors','Platform Screen Doors',"4 m metro platform screen wall with a pair of sliding glass doors."+U,part('CpScreenFrame',nocol=False),
   [kid('CpScreenDoorL',nocol=False),kid('CpScreenDoorR',nocol=False)],DOOR,2,0.3)
cp(A,'validator','Ticket Validator',"Yellow ticket validator on a post.",part('CpValidator',nocol=False),[],EP,1)
cp(I_,'trolleys','Luggage Trolleys',"Row of three nested luggage trolleys.",part('CpTrolleys',nocol=False),[],F2,1)
cp(I_,'vending','Vending Machine',"Drinks / snack vending machine (decorative).",part('CpVending',nocol=False),[],EP,2)
cp(I_,'bins','Trash Bins',"Two trash bins (general + recycling).",part('CpBins',nocol=False),[],F2,0.5)
cp(I_,'sosphone','Emergency Phone',"Yellow SOS emergency phone pillar.",part('CpSosPhone',nocol=False),[],EP,1)
cp(L,'dome','CCTV Dome Camera',"Dome camera on a 3 m pole with an arm. Use it to switch it on / off (red light).",part('CpDome',nocol=False),[kid('CpDomeLed')],EP,1)
cp(B,'toilet','Portable Toilet',"Portable toilet cabin. Use it to open / close the door (you can step inside).",part('CpToiletBody'),[kid('CpToiletDoor',ox=-0.42,oz=0.56)],DOOR,1)
cp(I_,'intercom','Intercom Post',"Waist-high drive-up intercom post with a speaker grille, call button and camera (unlike the tall PA mast).",part('CpIntercom',nocol=False),[],EP,1)
cp(B,'concreteblocks','Concrete Blocks',"Three interlocking 1.6 m concrete blocks (two below, one on top).",part('CpConcreteBlocks',nocol=False),[],WALL,3)

for section,f,name,text,main,kids,like,scale,size in CP:
    desc(f,name,text,main,kids,size=size,price=60)
# run-placed barriers (placed like fences, no posts)
RUNS=[('jersey','Jersey','Jersey Barrier','Concrete jersey barrier, 2 m per piece.',WALL,3,[(-0.5,0.4,0),(0.5,0.4,0)]),
      ('water','Water','Water-Filled Barrier','Red / white water-filled plastic barrier, 2 m per piece.',RF,0.5,[(-0.5,0.5,0),(0.5,0.5,0)]),
      ('sandbag','Sandbag','Sandbag Wall','Sandbag wall, 1 m high, 2 m per piece.',WALL,2,[(-0.5,0.5,0),(0.5,0.5,0)]),
      ('hesco','Hesco','Hesco Barrier','Mesh-and-fabric Hesco barrier, 1.4 m high, two 1 m cells per piece.',RF,1,[(-0.5,0.7,0),(0.5,0.7,0)]),
      ('bump','Bump','Speed Bump','Yellow / black speed bump, 2 m per piece: place it across the road. Vehicles and people drive / walk over it (it has no collision).',WALL,1,None),
      ('tape','Tape','Minefield Tape','Red / white warning tape on stakes, 2 m per piece (no collision).',F2,0.5,None),
      ('rumble','Rumble','Rumble Strips','Raised white rumble strips across the road, 2 m per piece (drive over them).',WALL,1,None),
      ('line','Line','Floor Line','Yellow floor / road line, 2 m per piece (flat).',WALL,0.5,None),
      ('steel','Steel','Steel Plate Wall','2.5 m steel plate wall, 2 m per piece.',RF,1,[(-0.5,1.0,0),(0.5,1.0,0),(-0.5,2.2,0),(0.5,2.2,0)]),
      ('trench','Trench','Trench Section','Trench, 2 m per piece: two timber-and-sandbag parapets with a duckboard walkway between them (built up above ground - building pieces cannot dig into the terrain).',WALL,3,[(x,0.6,z) for x in (-0.5,0.5) for z in (-1.45,1.45)]),
      ('ditch','Ditch','Anti-Tank Ditch','Anti-tank ditch, 2 m per piece: a V channel between two 1.4 m earth berms (built up above ground - building pieces cannot dig into the terrain).',WALL,4,[(x,0.6,z) for x in (-0.5,0.5) for z in (-1.8,1.8)]),
      ('glasswall','Glass','Glass Wall','2.5 m glass wall, 2 m per piece.',RF,1,[(-0.5,1.0,0),(0.5,1.0,0),(-0.5,2.2,0),(0.5,2.2,0)]),
      ('jerseyfence','JerseyFence','Jersey Barrier with Fence','Concrete jersey barrier with a 1.6 m mesh fence on top (2.4 m total), 2 m per piece.',WALL,4,[(-0.5,0.4,0),(0.5,0.4,0),(-0.5,1.6,0),(0.5,1.6,0)]),
      ('bchain','Bchain','Bollard Chain','Short bollards with a red / yellow chain between them, 2 m per piece.',F2,0.5,[(-1.0,0.4,0)]),
      ('platform','Platform','Platform Edge','Platform edge marking: white edge line and a yellow tactile warning strip, 2 m per piece (flat).',WALL,0.5,None)]
RTXT=" Placed like fences: click a start point, then an end point (keep clicking for corners, the other mouse button finishes). Hold Shift while deconstructing to remove the whole run."
# 0.6.1: runs whose section has its post / stake at the -X end only get an end post (placed at the open end of a run)
RUN_POSTS={'bchain':('Bchain','Bollard Chain Post','A single bollard: the bollard chain tool puts one at the open end of a run so the chain does not hang in the air.',[(0,0.4,0)]),
 'tape':('Tape','Minefield Tape Stake','A single stake: the minefield tape tool puts one at the open end of a run.',None),
 'steel':('Steel','Steel Plate Wall Post','A wall post: the steel plate wall tool puts one at the open end of a run.',[(0,1.0,0),(0,2.2,0)]),
 'glasswall':('Glass','Glass Wall Post','A frame post: the glass wall tool puts one at the open end of a run.',[(0,1.0,0),(0,2.2,0)])}
for fam,stem,name,text,like,scale,col in RUNS:
    desc(fam+'-section',name,text+RTXT,part(f'Cp{stem}Section',nocol=(col is None)),size=0.22,price=40)
    pk=part(f'Cp{RUN_POSTS[fam][0]}Post') if fam in RUN_POSTS else part(f'Cp{stem}Section')
    if fam in RUN_POSTS:
        st,pn,pt,pc=RUN_POSTS[fam]
        desc(fam+'-post',pn,pt,part(f'Cp{st}Post',nocol=(pc is None)),size=0.25,price=20)
    kids=[part(f'Cp{stem}Section') for _ in range(31)]+[pk,pk]
    desc(fam+'-preview',name+' Preview',"Preview used by the Perimeter fence tool (not buildable).",part(f'Cp{stem}Section'),kids,size=0.22,price=0,hidden=True)
CC={'CpBoomHousing':[(-0.35,0.5,0)],'CpBoomArm':[(x,0,0) for x in (1,2,3,4,5)],
    'CpSwingPost':[(0,0.6,0),(4,0.5,0)],'CpSwingArm':[(x,-0.1,0) for x in (1,2,3)],
    'CpCrashFrame':[(-2.4,0.8,0),(2.4,0.8,0)],'CpCrashBeam':[(x,0.75,0) for x in (-1.5,-0.5,0.5,1.5)],
    'CpBollard':[(0,0.6,0)],'CpBlockerPlate':[(x,0.03,1.4) for x in (-1.0,0.0,1.0)],
    'CpTrafficLight':[(0,1.0,0)],'CpStreetLamp':[(0,1.0,0)],'CpBollardLamp':[(0,0.5,0)],'CpFloodMast':[(0,1.0,0)],
    'CpCameraPole':[(0,1.0,0)],'CpBeacon':[(0,1.0,0)],'CpPanel':[(0,0.8,0)],'CpCardReader':[(0,0.7,0)],
    'CpSawhorse':[(0,0.6,0)],'CpRoadblock':[(-0.5,0.5,0),(0.5,0.5,0)],'CpHedgehog':[(0,0.5,0)],
    'CpHeightBar':[(-3.2,1.0,0),(3.2,1.0,0)],'CpContainer':[(x,1.3,0) for x in (-2.5,-1.5,-0.5,0.5,1.5,2.5)],
    'CpQueuePost':[(-1,0.5,0),(1,0.5,0)],'CpPlanter':[(-0.5,0.5,0),(0.5,0.5,0)],'CpFlagpole':[(0,1.0,0)]}
CC.update({'CpShutterFrame':[(-2.1,1.0,0),(2.1,1.0,0),(-2.1,2.6,0),(2.1,2.6,0)],
  'CpShutterCurtain':[(x,y,0) for x in (-1.5,-0.5,0.5,1.5) for y in (-1.0,-2.6)],
  'CpVaultFrame':[(-1.6,1.0,0),(1.6,1.0,0),(-1.6,2.6,0),(1.6,2.6,0),(0,3.0,0)],'CpVaultDoor':[(0.6,0,0.4),(1.25,0,0.4),(1.9,0,0.4),(1.25,-0.8,0.4),(1.25,0.8,0.4)],
  'CpSirenMast':[(0,1.0,0)],'CpRadarMast':[(0,0.8,0)],'CpHandScanner':[(0,0.7,0)],'CpGlassCounter':[(-0.6,0.5,0),(0.6,0.5,0),(-0.6,1.8,0),(0.6,1.8,0)],
  'CpTicketMachine':[(0,0.8,0)],'CpParkingMachine':[(0,0.8,0)],'CpBollardFixed':[(0,0.5,0)],'CpTyreStack':[(-0.65,0.5,0),(0,0.5,0),(0.65,0.5,0)],
  'CpCarWashFrame':[(-2.3,1.0,0),(2.3,1.0,0),(-2.3,2.6,0),(2.3,2.6,0)],'CpTollBooth':[(0,0.6,z) for z in (-2,-1,0,1,2)],
  'CpSignStop':[(0,1.0,0)],'CpSignNoEntry':[(0,1.0,0)],'CpSignStaff':[(0,1.0,0)],'CpSignHeight':[(0,1.0,0)],'CpSignWeight':[(0,1.0,0)],'CpSignMines':[(0,0.8,0)],
  'CpRadarMast':[(0,0.8,0)],'CpDepartureBoard':[(-1.4,1.0,0),(1.4,1.0,0)],'CpCarousel':[(x,0.4,0) for x in (-2,-1,0,1,2)],
  'CpGateDesk':[(-0.6,0.5,0),(0.6,0.5,0)],'CpBench':[(-0.6,0.4,0),(0.6,0.4,0)],'CpLockers':[(-0.45,1.0,0),(0.45,1.0,0)],'CpInfoDesk':[(0,0.5,0)],
  'CpCustomsTable':[(-0.5,0.5,0),(0.5,0.5,0)],'CpPaMast':[(0,1.0,0)],'CpCoffee':[(0,0.7,0)],'CpDesk':[(-0.4,0.4,0),(0.4,0.4,0)],'CpFiling':[(0,0.6,0)],
  'CpWindsockMast':[(0,1.0,0)],'CpRemovableBollard':[(0,0.6,0)]})
CC.update({'CpRanchPosts':[(-1.9,0.8,0),(1.9,0.8,0)],'CpRanchLeaf':[(x,0.8,0) for x in (0.6,1.8,3.0)],
  'CpChainGatePosts':[(-0.82,1.0,0),(0.82,1.0,0)],'CpChainGateLeaf':[(0.75,1.0,0)],
  'CpOrnPosts':[(-2.0,1.0,0),(2.0,1.0,0)],'CpOrnLeaf':[(0.5,1.0,0),(1.3,1.0,0)],
  'CpBifoldPosts':[(-2.48,1.0,0),(2.48,1.0,0)],'CpBifoldA':[(0.6,1.0,0)],'CpBifoldB':[(0.6,1.0,0)],
  'CpWatchtower':[(sx*1.2,0.5,sz*1.2) for sx in (-1,1) for sz in (-1,1)],'CpSearchTower':[(sx*0.55,0.5,sz*0.55) for sx in (-1,1) for sz in (-1,1)],
  'CpGenerator':[(-0.7,0.5,0),(0.7,0.5,0)],'CpFuelTank':[(-1.0,0.8,0),(0,0.8,0),(1.0,0.8,0)],'CpCrates':[(-0.45,0.4,0),(0.45,0.4,0)],
  'CpPallets':[(0,0.4,0)],'CpAmmoCrates':[(-0.35,0.3,0),(0.35,0.3,0)],'CpRadioStation':[(-0.5,0.5,0),(0.5,0.5,0)],
  'CpAntennaMast':[(0,0.5,0)],'CpSatDish':[(0,0.6,0)],'CpBarrel':[(0,0.5,0)],'CpHydrant':[(0,0.4,0)],'CpTrafficMirror':[(0,0.8,0)],
  'CpTicketBarrier':[(-0.35,0.5,0),(-0.25,0.6,1.2)],'CpFloodTrailer':[(-0.9,0.6,0),(0,0.6,0),(0.9,0.6,0)],
  'CpScreenFrame':[(-1.5,1.0,0),(1.5,1.0,0)],'CpScreenDoorL':[(-0.45,1.0,-0.05)],'CpScreenDoorR':[(0.45,1.0,-0.05)],
  'CpValidator':[(0,0.7,0)],'CpTrolleys':[(0,0.5,0),(0,0.5,0.5)],'CpVending':[(0,0.9,0)],'CpBins':[(-0.35,0.5,0),(0.35,0.5,0)],
  'CpSosPhone':[(0,1.0,0)],'CpIntercom':[(0,0.7,0)],'CpDome':[(0,1.0,0)],'CpConcreteBlocks':[(-0.8,0.4,0),(0.8,0.4,0),(0,1.2,0)]})
for fam,stem,name,text,like,scale,col in RUNS:
    if col: CC[f'Cp{stem}Section']=col
for fam,(st,pn,pt,pc) in RUN_POSTS.items():
    if pc: CC[f'Cp{st}Post']=pc
for k,v in CC.items():
    open(f'{M}/{k}.colliders','w').write(''.join(f'{x} {y} {z}\n' for x,y,z in v))
cats={}
for section,f,name,text,main,kids,like,scale,size in CP:
    e={"piece":"mod:"+f,"name":name,"like":like,"description":text}
    if scale!=1: e["costScale"]=scale
    cats.setdefault(section,[]).append(e)
for fam,stem,name,text,like,scale,col in RUNS:
    e={"piece":f"mod:{fam}-section","name":name,"like":like,"description":text+RTXT}
    if scale!=1: e["costScale"]=scale
    cats.setdefault({'trench':M_,'ditch':M_,'bump':Rd,'rumble':Rd,'line':S_,'tape':M_,'steel':M_,'glasswall':I_,'bchain':Rd,'platform':I_}.get(fam,B),[]).append(e)
    if fam in RUN_POSTS:
        cats.setdefault({'tape':M_,'steel':M_,'glasswall':I_,'bchain':Rd}[fam],[]).append({"piece":f"mod:{fam}-post","name":RUN_POSTS[fam][1],"like":like,"costScale":round(scale*0.5,3),"description":RUN_POSTS[fam][2]})
order=[A,Rd,B,M_,S_,I_,L]
menu['categories'][0]['entries']+=cats.pop(F_,[])
menu['categories']+= [{"category":c,"insertBefore":"Blocks","entries":cats[c]} for c in order]
json.dump(menu,open(ROOT+'/data/menu.json','w'),indent=2)

# (Only the Detail Parts pieces that exist in this game build are listed; the loader log showed Fence Border 01, Floor Fence
# 01/02, Wall Fence 01/02, Ext Fence 01 and Yellow Ladder 01-03 as "not found in this game build".)
# ---- 0.6.1: pieces moved over from the retired Detail Parts mod. These are the game's own (unlisted) pieces, referenced by
# descriptor name exactly as Detail Parts did, so placed copies in saves keep their game uid. The two editable signs are
# mod descriptors: their file names are chosen so the loader's stable uid ("edenmod:<mod>:<file>".hashCode) is the SAME
# uid they had under Detail Parts (detailparts:sign_large = 611617892, detailparts:sign_huge = 920186978).
import shutil
SIGNS=('sign_large-kwjtja','sign_huge-iytbmt')
for nb in SIGNS: shutil.copyfile(os.path.join(HERE,'signs',nb+'.json'),f'{D}/{nb}.json')
def dp(piece,name,like,desc): return {"piece":piece,"name":name,"like":like,"description":desc}
FENCE_DP=[dp("Fence 03","Fence 03","#107","A fence."),dp("Fence 02 Deco","Fence (decorated)","#107","A decorated fence."),
 dp("Wall Fence 11","Wall Railing 11","#107","A railing.")]
LAD=[dp("Ladder Wall 01","Wall Ladder 01","#106","A wall ladder (decorative)."),dp("Ladder Wall 02","Wall Ladder 02","#106","A wall ladder (decorative)."),
 dp("Ladder Wall Long 01","Long Wall Ladder","#106","A long wall ladder (decorative)."),
 dp("Beam Floor 01S","Floor Beam 1","Beam 09S FBX","A floor beam."),dp("Beam Floor 02S","Floor Beam 2","Beam 09S FBX","A floor beam."),
 dp("Beam Floor 03S","Floor Beam 3","Beam 09S FBX","A floor beam.")]
SIGN_DP=[{"piece":"mod:sign_large-kwjtja","name":"Editable Sign (Large)","like":"#132","description":"Shows a text. Twice the normal size.","previewScale":0.5},
 {"piece":"mod:sign_huge-iytbmt","name":"Editable Sign (Huge)","like":"#132","description":"Shows a text. Three times the normal size.","previewScale":0.3333}]
menu['categories'][0]['entries']+=FENCE_DP
for c in menu['categories']:
    if c['category']==S_: c['entries']+=SIGN_DP
menu['categories'].append({"category":"Ladders & Beams","insertBefore":"Blocks","entries":LAD})
json.dump(menu,open(ROOT+'/data/menu.json','w'),indent=2)
os.makedirs(ROOT+'/sounds',exist_ok=True)
shutil.copyfile(os.path.join(HERE,'..','sound','siren.ogg'),ROOT+'/sounds/siren.ogg')
