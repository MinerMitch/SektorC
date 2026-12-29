
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.fov_angle = 75.0
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
for name,lab,dm,back in [("insp_obl_nw_a","GE127_Lane_CityRing_CCW",1440,2500),("insp_obl_nw_b","GE127_Lane_CityRing_CW",200,2500)]:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    f=sp.get_direction_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    loc=(p.x-f.x*back, p.y-f.y*back, p.z+300)
    cap.set_actor_location_and_rotation(unreal.Vector(*loc), look(loc,(p.x,p.y,p.z+200)), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
# geometry of SM_Gebaeude_NordWest near road: list triangles? print bounds
a=acts["SM_Gebaeude_NordWest"]
o,e=a.get_actor_bounds(False); print("bounds", o, e)
print("ok")
