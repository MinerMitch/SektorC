import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
# grid traces over area where benches appear
seen={}
for x in range(-170000,-164000,250):
    for y in range(-98500,-94000,250):
        z0=20000.0
        for k in range(3):
            h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
            
            if h is None: break
            t=h.to_tuple()()
            if not t[0]: break
            a=t[9]; c=t[10]
            lb=a.get_actor_label() if a else "?"
            if lb not in seen:
                seen[lb]=0
                mn = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else (c.get_class().get_name() if c else None)
                print("HIT", lb, a.get_class().get_name() if a else None, mn, round(x), round(y), round(t[4].z))
            seen[lb]+=1
            z0=t[4].z-1
print(seen)
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    if any(s in lb.lower() for s in ('bank','bench','sitz','tram','haltest')):
        L=a.get_actor_location()
        print("NAME", lb, a.get_class().get_name(), round(L.x), round(L.y), round(L.z))
