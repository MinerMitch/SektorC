import unreal, json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
targets={'BP_SektorC_Offroad_Salzstrasse37':(-15853.0,-7424.0),'BP_Auto_Salzstrasse37':(-15277.0,-7823.0)}
bk={}
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in targets:
        l=a.get_actor_location(); r=a.get_actor_rotation()
        bk[lab]=[l.x,l.y,l.z,r.pitch,r.yaw,r.roll]
        x,y=targets[lab]
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,5000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        gz=None; info=[]
        for h in hits or []:
            t=h.to_tuple(); info.append((t[9].get_actor_label(), round(t[4].z)))
        gz=hits[0].to_tuple()[4].z if hits else l.z
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(x,y,gz+90.0), unreal.Rotator(roll=0.0,pitch=0.0,yaw=141.0), False, True)
        print('moved', lab, 'from', bk[lab], 'to', a.get_actor_location(), a.get_actor_rotation(), 'ground', info[:3])
json.dump(bk, open('D:/SektorC/Backups/GE131/playercars_before_park_GE131b.json','w'))
rt=unreal.RenderingLibrary.create_render_target2d(w, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=5000.0
cap.set_actor_location_and_rotation(unreal.Vector(-16300, -7100, 9000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131b", "top_parked.png")
eas.destroy_actor(cap)

