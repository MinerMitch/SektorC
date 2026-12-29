import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
targets={'BP_SektorC_Offroad_Salzstrasse37':(-16269.8,-7469.7,146.2),'BP_Auto_Salzstrasse37':(-15830.5,-7782.8,137.8)}
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in targets:
        x,y,yaw=targets[lab]
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,5000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        info=[]
        for h in hits or []:
            t=h.to_tuple(); info.append((t[9].get_actor_label() if t[9] else '?', round(t[4].z)))
        gz=None
        for nm,z in info:
            if not nm.startswith('BP_'):
                gz=z; break
        old=a.get_actor_location()
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(x,y,(gz if gz is not None else old.z)+90.0), unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), False, True)
        print('moved', lab, 'to', a.get_actor_location(), a.get_actor_rotation().yaw, 'ground', info[:3])
rt=unreal.RenderingLibrary.create_render_target2d(w, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=6000.0
cap.set_actor_location_and_rotation(unreal.Vector(-16050, -7600, 9000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "top_parked3.png")
eas.destroy_actor(cap)
