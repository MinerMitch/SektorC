
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.fov_angle = 60.0
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
shots=[
 ("insp_top_nordwest_bldg", (-182500,-98200,16000), 5200),
 ("insp_top_borna_1370", (-231300,-137300,14000), 5000),
 ("insp_top_borna_1600", (-241800,-160800,14000), 3500),
 ("insp_top_b95_3840", (-384000,-242500,14000), 2400),
 ("insp_top_b95_3960", (-396600,-242600,14000), 2300),
 ("insp_top_b95_4010", (-401500,-242700,12000), 2250),
 ("insp_top_b95_4075", (-407500,-243000,12000), 2200),
 ("insp_top_borna_2500", (-250300,-180000,14000), 3200),
]
for name, loc, tz in shots:
    tgt=(loc[0], loc[1]+1, tz)
    cap.set_actor_location_and_rotation(unreal.Vector(*loc), look(loc, tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
print("ok")
