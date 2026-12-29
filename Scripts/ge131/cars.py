import unreal, math, json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
line=json.load(open("D:/SektorC/Scripts/ge130/ribbon_line.json"))
def dist_line(x,y):
    best=1e9
    for k in range(len(line)-1):
        ax,ay=line[k][:2]; bx,by=line[k+1][:2]
        dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
        t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/L2)) if L2 else 0
        best=min(best, math.hypot(x-ax-t*dx, y-ay-t*dy))
    return best
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.static_mesh
        if not m: continue
        mn=m.get_name().lower()
        if not any(s in mn for s in ('veh','car','auto','suv','van','pkw')): continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                L=c.get_instance_transform(i, True).translation
                d=dist_line(L.x,L.y)
                if d<2000: print("ISM", a.get_actor_label(), c.get_name(), m.get_name(), i, round(L.x), round(L.y), round(L.z), round(d), c.is_visible(), a.get_editor_property('hidden'))
        else:
            L=c.get_world_location(); d=dist_line(L.x,L.y)
            if d<2000: print("SM", a.get_actor_label(), a.get_class().get_name(), m.get_name(), round(L.x), round(L.y), round(L.z), round(a.get_actor_rotation().yaw), round(d), c.is_visible(), a.get_editor_property('hidden'))
