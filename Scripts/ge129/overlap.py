
import unreal, math, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in","GE129_Lane_A72_south","GE129_Lane_A72_north"]
samples=[]
for lab in lanes:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length(); d=0
    while d<=ln:
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        samples.append((p.x,p.y,p.z,lab,d))
        d+=400
cell=5000
grid={}
for s in samples:
    grid.setdefault((int(s[0]//cell),int(s[1]//cell)),[]).append(s)
def near(x,y,r):
    best=None
    for i in range(int((x-r)//cell), int((x+r)//cell)+1):
        for j in range(int((y-r)//cell), int((y+r)//cell)+1):
            for s in grid.get((i,j),[]):
                dd=math.hypot(s[0]-x,s[1]-y)
                if dd<r and (best is None or dd<best[0]): best=(dd,s)
    return best
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
def road_below(x,y,z):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z), unreal.Vector(x,y,z-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((t[5].z, t[9].get_actor_label() if t[9] else "", m.get_name() if m else ""))
    return out
res=[]
for lab,a in acts.items():
    for comp in a.get_components_by_class(unreal.StaticMeshComponent):
        mesh=comp.static_mesh
        if not mesh: continue
        b=mesh.get_bounds()
        if isinstance(comp, unreal.InstancedStaticMeshComponent):
            insts=[(i, comp.get_instance_transform(i, True)) for i in range(comp.get_instance_count())]
        else:
            insts=[(-1, comp.get_world_transform())]
        for i,t in insts:
            l=t.translation; sc=t.scale3d
            rad=max(b.box_extent.x*abs(sc.x), b.box_extent.y*abs(sc.y))*1.45
            nb=near(l.x,l.y, rad+600)
            if not nb: continue
            # sample footprint points in local bounds
            rot=t.rotation.rotator()
            cy=math.cos(math.radians(rot.yaw)); sy=math.sin(math.radians(rot.yaw))
            hits=[]
            for fx in (-0.9,-0.45,0,0.45,0.9):
                for fy in (-0.9,-0.45,0,0.45,0.9):
                    lx=(b.origin.x+fx*b.box_extent.x)*sc.x; ly=(b.origin.y+fy*b.box_extent.y)*sc.y
                    px=l.x+lx*cy-ly*sy; py=l.y+lx*sy+ly*cy
                    topz=l.z+(b.origin.z+b.box_extent.z)*sc.z
                    for hz,ha,hm in road_below(px,py,topz+50):
                        if ("sphalt" in hm or "Fahrbahn" in hm) and hz < topz-30:
                            # road under object footprint; check object occupies near road height: bottom of object
                            botz=l.z+(b.origin.z-b.box_extent.z)*sc.z
                            if botz < hz+250:
                                hits.append((round(px),round(py),round(hz),ha[:24]))
                            break
            if hits:
                res.append(dict(actor=lab, comp=comp.get_name(), idx=i, mesh=mesh.get_name(), loc=[round(l.x),round(l.y),round(l.z)], yaw=round(rot.yaw,1), scale=[round(sc.x,3),round(sc.y,3),round(sc.z,3)], n=len(hits), hits=hits[:4], lane=nb[1][3], lane_d=round(nb[1][4]/100)))
for r in res:
    print(r["actor"], r["idx"], r["mesh"], r["loc"], "yaw", r["yaw"], "n", r["n"], r["lane"], r["lane_d"], r["hits"][:2])
print("total", len(res))
json.dump(res, open("D:/SektorC/Scripts/ge129/overlap.json","w"))
