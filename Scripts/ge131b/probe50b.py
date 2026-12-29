import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
cx,cy,cz=-185276.0,-98056.0,5238.0
# list static mesh actors near
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor) or not a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        o,e=a.get_actor_bounds(False)
        dx=max(abs(cx-o.x)-e.x,0); dy=max(abs(cy-o.y)-e.y,0)
        if math.hypot(dx,dy)<6000 and max(e.x,e.y)<30000:
            sms=a.get_components_by_class(unreal.StaticMeshComponent)
            print("SMA", a.get_actor_label(), a.get_class().get_name(), round(o.x),round(o.y),round(o.z), round(e.x),round(e.y),round(e.z), [c.static_mesh.get_name() if c.static_mesh else None for c in sms][:3], a.get_editor_property('hidden'))
yaw=math.degrees(math.atan2(-97795+98056, -188157+185276))
fx,fy=math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
rx,ry=-fy,fx
for s in range(-1000, 7001, 1000):
    for lat in range(-3000, 3001, 500):
        x=cx+fx*s+rx*lat; y=cy+fy*s+ry*lat
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,cz+6000), unreal.Vector(x,y,cz-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        names=[]
        for h in hits or []:
            tt=h.to_tuple(); comp=tt[9]; ip=tt[4]
            try:
                own=comp.get_owner().get_actor_label()
            except Exception:
                own='?'
            mn=comp.static_mesh.get_name() if hasattr(comp,'static_mesh') and comp.static_mesh else (comp.get_name() if comp else 'nocomp')
            names.append("%s/%s@%d"%(own, mn, round(ip.z)))
        print("T", s, lat, round(x), round(y), names[:8])

