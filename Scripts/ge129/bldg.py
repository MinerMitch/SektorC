
import unreal, math, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
B=json.load(open("D:/SektorC/Scripts/ge129/block.json"))
targets=set()
for lab,flags in B.items():
    for d,p,fs in flags:
        for f in fs:
            name = f[1] if f[0]=="VERT" else f[1]
            if "Gebaeude" in name or "gebaeude" in name: targets.add(name)
print(sorted(targets))
pts=[]
for lab,flags in B.items():
    for d,p,fs in flags:
        for f in fs:
            nm=f[1]
            if "Gebaeude" in nm or "gebaeude" in nm: pts.append((nm,f[2][0],f[2][1],lab,d))
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in"]
LS=[]
for lab in lanes:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length(); d=0
    while d<=ln:
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        LS.append((p.x,p.y,lab)); d+=300
out=[]
for t in sorted(targets):
    a=acts[t]
    for comp in a.get_components_by_class(unreal.StaticMeshComponent):
        mesh=comp.static_mesh; b=mesh.get_bounds()
        insts=[(i, comp.get_instance_transform(i, True)) for i in range(comp.get_instance_count())] if isinstance(comp, unreal.InstancedStaticMeshComponent) else [(-1, comp.get_world_transform())]
        for i,tr in insts:
            l=tr.translation
            if any(nm==t and math.hypot(l.x-x,l.y-y)<6000 for nm,x,y,lab,d in pts):
                # min distance of instance origin to lanes
                md=min(LS, key=lambda s: math.hypot(s[0]-l.x,s[1]-l.y))
                out.append((t,i,mesh.get_name(),(round(l.x),round(l.y),round(l.z)),round(tr.rotation.rotator().yaw,1),round(tr.scale3d.x,2),(round(b.box_extent.x),round(b.box_extent.y),round(b.box_extent.z)),(round(b.origin.z)), "laneDist", round(math.hypot(md[0]-l.x,md[1]-l.y)), md[2]))
for o in out: print(o)
json.dump(out, open("D:/SektorC/Scripts/ge129/bldg_inst.json","w"))
