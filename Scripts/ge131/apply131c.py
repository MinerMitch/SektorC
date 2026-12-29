
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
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
props=[("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36,"pole",None),
("HISM_NWO_Schild_Schild_306_Vorfahrtsstrasse",55,"fp",(90,250)),
("HISM_NWO_Schild_Schild_314_Parken",11,"fp",(90,150)),
("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",8,"fp",(300,450)),
("HISM_NWO_Verteilerkasten",87,"fp",(125,725)),
("HISM_NWO_Infotafel",5,"fp",(285,200)),
("HISM_NWO_Pflanzkuebel",103,"fp",(300,325)),
("HISM_NWO_Pflanzkuebel",154,"fp",(115,725)),
("HISM_GE123_P13_Dress_Laternen",39,"fp",(300,325))]
for lb,i,mode,par in props:
    c=comp(lb); t=c.get_instance_transform(i, True); L=t.translation
    if mode=="pole":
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
    gz0,_=ground(L.x,L.y,L.z+1500)
    nz = L.z + (gz-gz0) if (gz is not None and gz0 is not None) else L.z
    nt=unreal.Transform(location=unreal.Vector(nx,ny,nz), rotation=t.rotation.rotator(), scale=t.scale3d)
    ok=c.update_instance_transform(i, nt, True, True, True)
    t2=c.get_instance_transform(i, True).translation
    print("MOVED", lb, i, ok, "to", round(t2.x), round(t2.y), round(t2.z), "mats", sorted(mats(t2.x,t2.y)))
c=comp("HISM_GTA_Bruecken_Stein")
for i in (58,57):
    t=c.get_instance_transform(i, True); print("REMOVE stein", i, round(t.translation.x), round(t.translation.y), c.remove_instance(i))
print("stein count now", c.get_instance_count())

