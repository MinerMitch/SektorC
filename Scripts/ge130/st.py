import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
print("world", w.get_name(), "pie", les.is_in_play_in_editor())
print("dirty maps", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("dirty content", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
loc, rot = ues.get_level_viewport_camera_info()
print("cam", loc, rot)
acts = eas.get_all_level_actors()
print("actors", len(acts))
hidden=[]
for a in acts:
    hid = a.is_hidden_ed()
    comps_hidden = [c.get_name() for c in a.get_components_by_class(unreal.PrimitiveComponent) if not c.is_visible()]
    if hid or comps_hidden:
        hidden.append((a.get_actor_label(), hid, comps_hidden[:3]))
print("hidden count", len(hidden))
for h in hidden[:80]: print("H", h)
for a in acts:
    lb=a.get_actor_label()
    if lb in ("CRO_NWO_Roads_Overlay","GE118_LeipzigerStr_Asphalt_Ribbon") or lb.startswith("SM_Gelaende"):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m=c.static_mesh
            print("MESH", lb, c.get_name(), m.get_path_name() if m else None)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-159766.3, -88672.6, 6686.36), unreal.Rotator(0.0, -26.4, -14.97))
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
c.fov_angle = 90.0
c.capture_scene(); c.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", "st_viewport.png")
eas.destroy_actor(cap)
print("ok")
