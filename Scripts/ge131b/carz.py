import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37','SC_PlayerStart_Salzstrasse37'):
        l=a.get_actor_location(); r=a.get_actor_rotation(); o,e=a.get_actor_bounds(False)
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x,l.y,l.z-5 if lab.startswith('BP') else 6000), unreal.Vector(l.x,l.y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        gz=[(t[9].get_actor_label() if t[9] else '?', round(t[4].z)) for t in [h.to_tuple() for h in hits or []]][:3]
        print(lab, round(l.x,1), round(l.y,1), round(l.z,1), round(r.pitch,1), round(r.yaw,1), round(r.roll,1), 'bottom', round(o.z-e.z,1), 'ground', gz)
