import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-76429,-36192,3741+220), unreal.Rotator(roll=0.0, pitch=-6.0, yaw=-142))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False; cc.fov_angle=80.0
def shot(name):
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131/hide", name)
for lb in ['CRO_NWO_Roads_Overlay','GE118_LeipzigerStr_Asphalt_Ribbon']:
    acts[lb].set_actor_hidden_in_game(True)
    shot('hide_'+lb+'.png')
    acts[lb].set_actor_hidden_in_game(False)
# also check material of overlay beneath
shot('base.png')
eas.destroy_actor(cap)
print('done')
