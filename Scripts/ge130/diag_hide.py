
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
loc, rot = ues.get_level_viewport_camera_info()
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
c.fov_angle = 90.0
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
groups = {
 "none": [],
 "ribbon": ["GE118_LeipzigerStr_Asphalt_Ribbon"],
 "cro": ["CRO_NWO_Roads_Overlay"],
 "strassenNW": ["SM_Strassen_NordWest"],
 "bordNW": ["SM_NWO_Bordsteine_NordWest"],
 "flicken": ["HISM_AAA_Asphaltflicken"],
}
for k, labs in groups.items():
    for l in labs: acts[l].set_is_temporarily_hidden_in_editor(True)
    c.capture_scene(); c.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", "diag_hide_" + k + ".png")
    for l in labs: acts[l].set_is_temporarily_hidden_in_editor(False)
# also list other road-like actors near view
for a in eas.get_all_level_actors():
    o,e = a.get_actor_bounds(False)
    if abs(-156000-o.x) <= e.x and abs(-89000-o.y) <= e.y:
        lb=a.get_actor_label()
        if any(s in lb for s in ["Strass","Road","Ribbon","Overlay","Bord","Weg","Fahrbahn","Mark","Flicken","Asphalt","Pfad","Gehweg"]):
            print(lb, a.get_class().get_name(), [ (cc.static_mesh.get_name() if cc.static_mesh else "") for cc in a.get_components_by_class(unreal.StaticMeshComponent)])
eas.destroy_actor(cap)
print("ok")
