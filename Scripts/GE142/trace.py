import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
names = ["SC_PlayerStart_Salzstrasse37","BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37"]
ignore = [acts[n] for n in names]
for n in names:
    a = acts[n]; l = a.get_actor_location()
    o, e = a.get_actor_bounds(False)
    print("==", n, "bounds origin z %.1f ext z %.1f bottom %.1f" % (o.z, e.z, o.z-e.z))
    for ch_name, ch in (("VIS", unreal.TraceTypeQuery.ECC_VISIBILITY), ("CAM", unreal.TraceTypeQuery.ECC_CAMERA)):
        res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x, l.y, l.z+400), unreal.Vector(l.x, l.y, l.z-800), ch, True, ignore, unreal.DrawDebugTrace.NONE, True)
        hits=[]
        for h in res or []:
            t = h.to_tuple()
            if t[0]:
                hits.append("%s z=%.2f" % (t[9].get_actor_label() if t[9] else "?", t[4].z))
        print("  ", ch_name, hits)
    # sample around
    for dx,dy in ((150,0),(-150,0),(0,150),(0,-150)):
        res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x+dx, l.y+dy, l.z+400), unreal.Vector(l.x+dx, l.y+dy, l.z-800), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
        hits=[]
        for h in res or []:
            t = h.to_tuple()
            if t[0]:
                hits.append("%s z=%.2f" % (t[9].get_actor_label() if t[9] else "?", t[4].z))
        print("   off", dx, dy, hits[:3])
