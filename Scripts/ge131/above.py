import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-167696,-97859
seen=set()
for x in range(-171000,-164000,150):
    for y in range(-98500,-95000,150):
        z0=20000.0
        for k in range(4):
            h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
            if h is None: break
            t=h.to_tuple()
            if not t[0]: break
            a=t[9]; c=t[10]
            lb=a.get_actor_label() if a else "?"
            if t[4].z > 4790 and lb not in ("GE118_LeipzigerStr_Asphalt_Ribbon",) and (lb, round(t[4].z/50)) not in seen:
                seen.add((lb, round(t[4].z/50)))
                mn = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else (c.get_class().get_name() if c else None)
                print("ABOVE", lb, a.get_class().get_name(), c.get_name() if c else None, mn, round(x), round(y), round(t[4].z), "item", t[11] if len(t)>11 else None)
            z0=t[4].z-1
print("done")
