import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
x,y,z=-167696,-97859,4779
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(x+2500,y+1500,z+1800), unreal.Rotator(roll=0.0, pitch=-30.0, yaw=math.degrees(math.atan2(-1500,-2500))))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n):
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131/props", n)
shot("br_base.png")
for lb in ["HISM_GTA_Bruecken_Fussgaenger","HISM_GTA_Bruecken_Stein"]:
    acts[lb].set_actor_hidden_in_game(True); shot("br_hide_"+lb+".png"); acts[lb].set_actor_hidden_in_game(False)
# list components of those actors
for lb in ["HISM_GTA_Bruecken_Fussgaenger","HISM_GTA_Bruecken_Stein"]:
    a=acts[lb]
    print(lb, a.get_class().get_name(), [ (c.get_name(), c.get_class().get_name()) for c in a.get_components_by_class(unreal.ActorComponent)][:10])
eas.destroy_actor(cap)
