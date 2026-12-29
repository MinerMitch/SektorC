import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37'):
        l=a.get_actor_location()
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x,l.y,6000), unreal.Vector(l.x,l.y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        gz=None
        for h in hits or []:
            t=h.to_tuple()
            nm=t[9].get_actor_label() if t[9] else '?'
            print(lab, 'hit', nm, round(t[4].z))
            if gz is None and not nm.startswith('BP_'):
                gz=t[4].z
        if gz is None:
            for dx,dy in ((300,0),(-300,0),(0,300),(0,-300)):
                hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x+dx,l.y+dy,6000), unreal.Vector(l.x+dx,l.y+dy,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
                for h in hits or []:
                    t=h.to_tuple(); nm=t[9].get_actor_label() if t[9] else '?'
                    if not nm.startswith('BP_'):
                        gz=t[4].z; break
                if gz is not None: break
        a.modify()
        a.set_actor_location(unreal.Vector(l.x,l.y,gz+90.0), False, True)
        print('z', lab, round(gz), a.get_actor_location().z)
