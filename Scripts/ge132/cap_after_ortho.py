import unreal, os

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
rl = unreal.RenderingLibrary

# 1. Check real hi-res triangle count & nanite status of our 3 meshes
for name in ("SM_KreuzChemnitz_OSM_GE132", "SM_A4_Complete_OSM_GE132", "SM_LeipzigerStr_OSM_GE132"):
    sm = unreal.EditorAssetLibrary.load_asset(f"/Game/SektorC/AutobahnOSMFix_GE132/{name}")
    dm = unreal.DynamicMesh()
    lod = unreal.GeometryScriptMeshReadLOD()
    lod.lod_type = unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL
    r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod)
    if isinstance(r, tuple): dm = r[0]
    ns = sm.get_editor_property("nanite_settings")
    print(f"{name}: lod0_tris={sm.get_num_triangles(0)}, hires_tris={dm.get_triangle_count()}, nanite={ns.enabled if ns else None}")

# 2. Capture 3 AFTER orthographic top-down views
out_dir = "C:/Users/heini/ge132_stage"
os.makedirs(out_dir, exist_ok=True)
views = [
    ("after_kreuz.png",    -504700.0, -104750.0, 160000.0),
    ("after_mitte.png",    -319800.0, -189500.0, 120000.0),
    ("after_corridor.png", -290000.0, -135000.0, 560000.0),
]
rt = rl.create_render_target2d(w, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 150000), unreal.Rotator(0, -90, -90))
cc = cap.capture_component2d
cc.texture_target = rt
cc.projection_type = unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.show_flag_settings = [unreal.EngineShowFlagsSetting("Fog", False)]

for fname, cx, cy, ortho_w in views:
    cap.set_actor_location(unreal.Vector(cx, cy, 120000.0), False, False)
    cap.set_actor_rotation(unreal.Rotator(0.0, -90.0, -90.0), False)
    cc.ortho_width = ortho_w
    cc.capture_scene()
    rl.export_render_target(w, rt, out_dir, fname)
    print("EXPORTED:", fname)

eas.destroy_actor(cap)
