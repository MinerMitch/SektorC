
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
a=acts["CRO_NWO_Roads_Overlay"]
c=a.get_component_by_class(unreal.StaticMeshComponent)
dst = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_CRO_NWO_Roads_Overlay_Cut")
print("before", c.static_mesh.get_path_name())
c.set_static_mesh(dst)
print("after", c.static_mesh.get_path_name(), [ (c.get_material(i).get_name() if c.get_material(i) else None) for i in range(c.get_num_materials())], c.get_collision_enabled())
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst_):
    dx, dy, dz = dst_.x-src.x, dst_.y-src.y, dst_.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
loc, rot = ues.get_level_viewport_camera_info()
cc.fov_angle = 90.0
cap.set_actor_location_and_rotation(loc, rot, False, True)
cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", "mid_01_viewport_crocut.png")
cc.fov_angle = 75.0
J = unreal.Vector(-146500, -86800, 5000)
for name, l in [("mid_02_kreuzung_crocut", unreal.Vector(-146500-9000, -86800-5000, 8500)), ("mid_02c_kreuzung_north_crocut", unreal.Vector(-146500+6000, -86800+7000, 8000))]:
    cap.set_actor_location_and_rotation(l, look(l, J), False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", name + ".png")
eas.destroy_actor(cap)
print("ok")
