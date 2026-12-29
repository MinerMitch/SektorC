
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
APPLY=False
def mats(x,y): return set(q[1] for q in rib(x,y))
def ground(x,y,ztop):
    ign=[]
    z0=ztop
    for k in range(8):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,ztop-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: return None,None
        tt=h.to_tuple()
        if not tt[0]: return None,None
        a=tt[9]; lb=a.get_actor_label() if a else "?"
        if any(s in lb for s in ("Ribbon","Gelaende","Roads","Sidewalk","Bridge","Bruecke","Landscape","Terrain","Boden")):
            return tt[4].z, lb
        ign.append(a); z0=tt[4].z-0.5
    return None,None
def comp(lb): return acts[lb].get_component_by_class(unreal.InstancedStaticMeshComponent)
# props: (label, idx, mode, param)
props=[("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36,"pole",None),
("HISM_NWO_Schild_Schild_306_Vorfahrtsstrasse",55,"fp",(90,250)),
("HISM_NWO_Schild_Schild_314_Parken",11,"fp",(90,150)),
("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",8,"fp",(300,450)),
("HISM_NWO_Verteilerkasten",87,"fp",(125,725)),
("HISM_NWO_Infotafel",5,"fp",(285,200)),
("HISM_NWO_Pflanzkuebel",103,"fp",(300,325)),
("HISM_NWO_Pflanzkuebel",154,"fp",(115,725)),
("HISM_GE123_P13_Dress_Laternen",39,"fp",(300,325))]
log=[]
for lb,i,mode,par in props:
    c=comp(lb); t=c.get_instance_transform(i, True); L=t.translation
    if mode=="pole":
        # find nearest sidewalk point for pivot, keep going 60cm into sidewalk
        best=None
        for k in range(72):
            ang=k*5*math.pi/180
            for d in range(50,2001,25):
                x,y=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
                if 2 in mats(x,y) and not ({0,1}&mats(x,y)):
                    if best is None or d<best[0]: best=(d,ang)
                    break
        d,ang=best
        nx,ny=L.x+(d+80)*math.cos(ang), L.y+(d+80)*math.sin(ang)
    else:
        a,d=par; ang=math.radians(a); nx,ny=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
    gz,gl=ground(nx,ny,L.z+1500)
    nz = gz if gz is not None else L.z
    print("MOVE", lb, i, "from", round(L.x), round(L.y), round(L.z), "to", round(nx), round(ny), round(nz), "ground", gl, "mats", sorted(mats(nx,ny)))
    if APPLY:
        nt=unreal.Transform(location=unreal.Vector(nx,ny,nz), rotation=t.rotation.rotator(), scale=t.scale3d)
        c.update_instance_transform(i, nt, True, True, True)
# cars
cars=[("HISM_NWO_Auto_Limousine_Rot",1),("HISM_NWO_Auto_Limousine_Grau",5),("HISM_NWO_Auto_Limousine_Grau",19)]
for lb,i in cars:
    c=comp(lb); t=c.get_instance_transform(i, True); L=t.translation; b=c.static_mesh.get_bounds()
    yaw=t.rotation.rotator().yaw
    best=None
    for da in range(-180,180,3):
        nyaw=yaw+da
        tt=unreal.Transform(location=L, rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=nyaw), scale=t.scale3d)
        fx=tt.transform_direction(unreal.Vector(1,0,0))
        # forward should align with road: check asphalt continues along +/- forward far
        score=0
        for s in range(-1500,1501,250):
            for lat in (-900,0,900):
                px=L.x+fx.x*s - fx.y*lat; py=L.y+fx.y*s + fx.x*lat
                if 0 in mats(px,py): score+=1
        if best is None or score>best[0]: best=(score, nyaw, da)
    print("CAR", lb, i, "yaw", round(yaw), "best parallel yaw", round(best[1]), "delta", best[2], "score", best[0])

