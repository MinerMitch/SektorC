import unreal, os

EAL = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()
rl = unreal.RenderingLibrary

DEST = "/Game/SektorC/AutobahnOSMFix_GE132"
MAT_MAP = {
    "M_Asphalt_A72_Autobahn_GE113": "/Game/SektorC/PhotoPass2_GE113/Materials/M_Asphalt_A72_Autobahn_GE113",
    "M_A72_Markierung_Weiss":       "/Game/SektorC/Map/Erweiterung_ChemnitzWest/M_A72_Markierung_Weiss",
    "M_A72_Guardrail_PBR":          "/Game/SektorC/Map/Erweiterung_Leipzig/Materials/M_A72_Guardrail_PBR",
    "M_A72_Median_PBR":             "/Game/SektorC/Map/Erweiterung_Leipzig/Materials/M_A72_Median_PBR",
    "M_Bridge_Concrete_PBR":        "/Game/SektorC/Map/Erweiterung_Leipzig/Materials/M_Bridge_Concrete_PBR",
    "M_B95_Asphalt_4Lane_GE116":    "/Game/SektorC/PhotoPass5_GE116/Materials/M_B95_Asphalt_4Lane_GE116",
}
LOADED_MATS = {k: EAL.load_asset(p) for k, p in MAT_MAP.items()}

meshes = [
    ("SM_KreuzChemnitz_OSM_GE132", "D:/SektorC/Scripts/ge132/meshes/SM_KreuzChemnitz_OSM_GE132.obj"),
    ("SM_A4_Complete_OSM_GE132",   "D:/SektorC/Scripts/ge132/meshes/SM_A4_Complete_OSM_GE132.obj"),
    ("SM_LeipzigerStr_OSM_GE132",  "D:/SektorC/Scripts/ge132/meshes/SM_LeipzigerStr_OSM_GE132.obj"),
]
tasks = []
for name, fpath in meshes:
    t = unreal.AssetImportTask()
    t.filename = fpath
    t.destination_path = DEST
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = False
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for name, _ in meshes:
    apath = f"{DEST}/{name}"
    sm = EAL.load_asset(apath)
    sm.modify()
    # Disable Nanite so LOD0 and ComplexAsSimple collision use 100% of triangles!
    ns = sm.get_editor_property("nanite_settings")
    if ns:
        ns.enabled = False
        sm.set_editor_property("nanite_settings", ns)
    for idx, sl in enumerate(sm.static_materials):
        sname = str(sl.material_slot_name)
        for mk, mv in LOADED_MATS.items():
            if mk in sname and mv:
                sm.set_material(idx, mv)
                break
    bs = sm.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    # Rebuild mesh render/physics data cleanly
    unreal.EditorStaticMeshLibrary.set_allow_cpu_access(sm, True) if hasattr(unreal, "EditorStaticMeshLibrary") else None
    EAL.save_asset(apath)
    a = acts.get("SC_" + name)
    if a:
        a.static_mesh_component.set_static_mesh(sm)
        a.static_mesh_component.set_collision_profile_name("BlockAll")
    print(f"UPDATED {name}: lod0_tris={sm.get_num_triangles(0)}, nanite={sm.get_editor_property('nanite_settings').enabled}")

# Save level + all dirty packages
EAL.save_directory(DEST, only_if_is_dirty=True, recursive=True)
les.save_current_level()
print("SAVED LEVEL & ASSETS")

# Capture fresh AFTER orthographic views for our final 01_osm_overlay_kreuz_und_leipziger.png
out_dir = "C:/Users/heini/ge132_stage"
os.makedirs(out_dir, exist_ok=True)
views = [
    ("final_kreuz.png",    -504700.0, -104750.0, 160000.0),
    ("final_mitte.png",    -319800.0, -189500.0, 120000.0),
    ("final_corridor.png", -290000.0, -135000.0, 560000.0),
]
rt = rl.create_render_target2d(w, 1200, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 150000), unreal.Rotator(0, -90, -90))
cc = cap.capture_component2d
cc.texture_target = rt
cc.projection_type = unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.show_flag_settings = [unreal.EngineShowFlagsSetting("Fog", False)]

for fname, cx, cy, ow in views:
    cap.set_actor_location(unreal.Vector(cx, cy, 120000.0), False, False)
    cap.set_actor_rotation(unreal.Rotator(0.0, -90.0, -90.0), False)
    cc.ortho_width = ow
    cc.capture_scene()
    rl.export_render_target(w, rt, out_dir, fname)
eas.destroy_actor(cap)
print("CAPTURED FINAL ORTHO")
