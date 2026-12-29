import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
car=[a for a in eas.get_all_level_actors() if a.get_actor_label()=='BP_Auto_Salzstrasse37'][0]
for xx,yy,yaw in [(-15830.5,-7782.8,137.8),(-16200,-8050,140.0)]:
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(xx,yy,6000), unreal.Vector(xx,yy,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    gz=None; info=[]
    for h in hits or []:
        t=h.to_tuple(); nm=t[9].get_actor_label() if t[9] else '?'
        info.append((nm, round(t[4].z)))
        if gz is None and not nm.startswith('BP_'): gz=t[4].z
    car.modify()
    car.set_actor_location_and_rotation(unreal.Vector(xx,yy,gz+90), unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), False, True)
    print('try', xx, yy, info[:3])
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    break
