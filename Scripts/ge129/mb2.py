
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
comp=acts["HISM_ChemnitzWest_Gebaeude_gewerbe"].get_component_by_class(unreal.InstancedStaticMeshComponent)
tr=comp.get_instance_transform(48, True)
nt=unreal.Transform(location=unreal.Vector(tr.translation.x,tr.translation.y,2247.0), rotation=tr.rotation.rotator(), scale=tr.scale3d)
comp.update_instance_transform(48, nt, True, True, True)
acts["HISM_ChemnitzWest_Gebaeude_gewerbe"].modify()
print(comp.get_instance_transform(48, True).translation)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
c = cap.capture_component2d; c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.fov_angle = 60.0
for name,x,y,z in [("mb_c02",-244800,-161400,3370),("mb_gw48",-403325,-239923,2247)]:
    cap.set_actor_location_and_rotation(unreal.Vector(x,y,z+9000), unreal.Rotator(0,-90,0), False, True)
    c.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", name+".png")
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
c.fov_angle=70
for name,x,y,z in [("mb_c02_eye",-244800,-161400,3370),("mb_gw48_eye",-403325,-239923,2247)]:
    src=(x+5000,y+5000,z+1500)
    cap.set_actor_location_and_rotation(unreal.Vector(*src), look(src,(x,y,z+300)), False, True)
    c.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", name+".png")
eas.destroy_actor(cap)
