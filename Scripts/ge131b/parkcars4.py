import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
# shift toward road (smaller lateral offset) and along road a bit
targets={'BP_SektorC_Offroad_Salzstrasse37':(-15375.0,-6745.0,144.8),'BP_Auto_Salzstrasse37':(-14805.0,-7175.0,138.0)}
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in targets:
        x,y,yaw=targets[lab]
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        info=[]
        for h in hits or []:
            t=h.to_tuple(); info.append((t[9].get_actor_label() if t[9] else '?', round(t[4].z)))
        gz=None
        for nm,z in info:
            if not nm.startswith('BP_'):
                gz=z; break
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(x,y,(gz if gz is not None else 1900)+80.0), unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), False, True)
        print('moved', lab, a.get_actor_location(), 'ground', info[:3])
rt=unreal.RenderingLibrary.create_render_target2d(w, 1200, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=4500.0
cap.set_actor_location_and_rotation(unreal.Vector(-15300, -6950, 12000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "top_parked5.png")
eas.destroy_actor(cap)
