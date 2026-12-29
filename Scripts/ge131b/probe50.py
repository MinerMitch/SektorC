import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
cx,cy,cz=-185276.0,-98056.0,5238.0
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        n=c.get_instance_count()
        for i in range(n):
            t=c.get_instance_transform(i, True)
            l=t.translation
            if math.hypot(l.x-cx,l.y-cy)<7000:
                m=c.static_mesh
                print("INST", a.get_actor_label(), i, m.get_name() if m else None, round(l.x), round(l.y), round(l.z), round(t.rotation.rotator().yaw,1))
# traces across road
yaw=math.degrees(math.atan2(-97795+98056, -188157+185276))
print("yaw", yaw)
fx,fy=math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
rx,ry=-fy,fx
for s in range(-2000, 8001, 1000):
    for lat in range(-2500, 2501, 500):
        x=cx+fx*s+rx*lat; y=cy+fy*s+ry*lat
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,cz+6000), unreal.Vector(x,y,cz-3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        names=[]
        for h in hits or []:
            tt=h.to_tuple(); comp=tt[9]; ip=tt[4]
            if comp: names.append("%s/%s@%d"%(comp.get_owner().get_actor_label(), comp.static_mesh.get_name() if hasattr(comp,'static_mesh') and comp.static_mesh else comp.get_name(), round(ip.z)))
        print("T", s, lat, round(x), round(y), names[:6])

