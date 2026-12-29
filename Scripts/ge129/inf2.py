
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d; comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.fov_angle = 60.0
cap.set_actor_location_and_rotation(unreal.Vector(-79485,-38354,3880+3500), unreal.Rotator(0,-90,0), False, True)
comp.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "info_top.png")
eas.destroy_actor(cap)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
for lab in ["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW"]:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    k=sp.find_input_key_closest_to_world_location(unreal.Vector(-79485,-38354,3726))
    p=sp.get_location_at_spline_input_key(k, unreal.SplineCoordinateSpace.WORLD)
    r=sp.get_right_vector_at_spline_input_key(k, unreal.SplineCoordinateSpace.WORLD)
    d=sp.get_distance_along_spline_at_spline_input_key(k)
    lat=( -79485-p.x)*r.x + (-38354-p.y)*r.y
    print(lab, round(d), round(lat), [round(p.x),round(p.y),round(p.z)])
