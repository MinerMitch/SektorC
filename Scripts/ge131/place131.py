
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
targets=[("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36),("HISM_NWO_Schild_Schild_306_Vorfahrtsstrasse",55),("HISM_NWO_Schild_Schild_314_Parken",11),
("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",8),("HISM_NWO_Verteilerkasten",87),("HISM_NWO_Infotafel",5),("HISM_NWO_Pflanzkuebel",103),("HISM_NWO_Pflanzkuebel",154),
("HISM_GE123_P13_Dress_Laternen",39),("HISM_NWO_Auto_Limousine_Rot",1),("HISM_NWO_Auto_Limousine_Grau",5),("HISM_NWO_Auto_Limousine_Grau",19),("HISM_NWO_Auto_Kombi_Gruen",7)]
def mats(x,y): return set(q[1] for q in rib(x,y))
def samples(t,b):
    pts=[]
    for fx in (-1,-0.5,0,0.5,1):
        for fy in (-1,-0.5,0,0.5,1):
            wp=t.transform_location(unreal.Vector(b.origin.x+fx*b.box_extent.x, b.origin.y+fy*b.box_extent.y, b.origin.z))
            pts.append((wp.x-t.translation.x, wp.y-t.translation.y))
    return pts
def bad(pts,x,y,allow_sidewalk_only):
    n=0
    for dx,dy in pts:
        mm=mats(x+dx,y+dy)
        if 0 in mm or 1 in mm: n+=1
        elif allow_sidewalk_only and 2 not in mm: n+=0
    return n
# other obstacles near: collect instance centers of props
props=[]
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.static_mesh: continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                L=c.get_instance_transform(i, True).translation
                props.append((a.get_actor_label(), i, L.x, L.y))
        else:
            L=c.get_world_location(); props.append((a.get_actor_label(), -1, L.x, L.y))
for lb,i in targets:
    c=acts[lb].get_component_by_class(unreal.InstancedStaticMeshComponent)
    t=c.get_instance_transform(i, True); b=c.static_mesh.get_bounds(); L=t.translation
    pts=samples(t,b)
    cands=[]
    for k in range(72):
        ang=k*5*math.pi/180
        dx,dy=math.cos(ang),math.sin(ang)
        for d in range(50,3001,25):
            x,y=L.x+dx*d, L.y+dy*d
            if bad(pts,x,y,False)==0:
                # sidewalk preference: center on sidewalk
                onside = 2 in mats(x,y)
                # nearest other prop
                near=min((math.hypot(px-x,py-y) for (pl,pi,px,py) in props if not (pl==lb and pi==i)), default=9999)
                cands.append((d, round(math.degrees(ang)), round(x), round(y), onside, round(near)))
                break
    cands.sort()
    print("==", lb, i, "now bad", bad(pts,L.x,L.y,False))
    for cc in cands[:10]: print("   ", cc)

