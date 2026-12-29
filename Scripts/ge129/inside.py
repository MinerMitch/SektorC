
import unreal, math, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in","GE129_Lane_A72_south","GE129_Lane_A72_north"]
LS=[]
for lab in lanes:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length(); d=0
    while d<=ln:
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        f=sp.get_direction_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        LS.append((p.x,p.y,p.z,f.x,f.y,lab,d))
        d+=200
cell=4000; grid={}
for s in LS: grid.setdefault((int(s[0]//cell),int(s[1]//cell)),[]).append(s)
def nearpts(x,y,r):
    out=[]
    for i in range(int((x-r)//cell), int((x+r)//cell)+1):
        for j in range(int((y-r)//cell), int((y+r)//cell)+1):
            for s in grid.get((i,j),[]):
                if math.hypot(s[0]-x,s[1]-y)<r: out.append(s)
    return out
names=[l for l in acts if ("Gebaeude" in l or "gebaeude" in l or "Haus" in l or "Infotafel" in l or "Litfass" in l or "Baum" in l or "Tree" in l or "Auto_" in l or "Prop" in l or "Bench" in l or "Bank" in l)]
res=[]
for lab in names:
    a=acts[lab]
    for comp in a.get_components_by_class(unreal.StaticMeshComponent):
        if not isinstance(comp, unreal.InstancedStaticMeshComponent): continue
        mesh=comp.static_mesh; b=mesh.get_bounds()
        for i in range(comp.get_instance_count()):
            tr=comp.get_instance_transform(i, True)
            l=tr.translation; sc=tr.scale3d; yaw=math.radians(tr.rotation.rotator().yaw)
            cy,sy=math.cos(yaw),math.sin(yaw)
            ex=b.box_extent.x*abs(sc.x); ey=b.box_extent.y*abs(sc.y)
            rad=math.hypot(ex,ey)
            cand=nearpts(l.x,l.y,rad+300)
            if not cand: continue
            # center of footprint
            cx=l.x+(b.origin.x*sc.x)*cy-(b.origin.y*sc.y)*sy
            cyy=l.y+(b.origin.x*sc.x)*sy+(b.origin.y*sc.y)*cy
            inside=[]
            for s in cand:
                dx=s[0]-l.x; dy=s[1]-l.y
                lx=dx*cy+dy*sy; ly=-dx*sy+dy*cy
                if abs(lx-b.origin.x*sc.x) <= ex and abs(ly-b.origin.y*sc.y) <= ey:
                    inside.append(s)
            if inside:
                res.append(dict(actor=lab, idx=i, mesh=mesh.get_name(), loc=[l.x,l.y,l.z], yaw=math.degrees(yaw), scale=sc.x, ext=[ex,ey], n=len(inside), lanes=sorted(set(s[5] for s in inside)), d=[round(min(s[6] for s in inside)/100), round(max(s[6] for s in inside)/100)]))
for r in res:
    print(r["actor"], r["idx"], r["mesh"], [round(v) for v in r["loc"]], "yaw", round(r["yaw"],1), "ext", [round(v) for v in r["ext"]], "n", r["n"], r["lanes"], r["d"])
print("total", len(res))
json.dump(res, open("D:/SektorC/Scripts/ge129/inside.json","w"))
