
import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

names = ["SM_Gelaende_West", "SM_Gelaende_Ost", "SM_Gelaende_Nord"]
fbx_dir = r"D:\SektorC\Assets\Erweiterung_NWO\models"
dest_path = "/Game/SektorC/Map/Erweiterung_NWO/Meshes"

saved_mats = {}
for nm in names:
    sm = unreal.EditorAssetLibrary.load_asset(f"{dest_path}/{nm}.{nm}")
    if sm:
        saved_mats[nm] = [(str(s.material_slot_name), s.material_interface) for s in sm.static_materials]

tasks = []
for nm in names:
    task = unreal.AssetImportTask()
    task.filename = os.path.join(fbx_dir, f"{nm}.fbx")
    task.destination_path = dest_path
    task.destination_name = nm
    task.replace_existing = True
    task.replace_existing_settings = False
    task.automated = True
    task.save = False
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_textures = False
    opts.import_materials = False
    opts.import_as_skeletal = False
    opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.generate_lightmap_u_vs = False
    opts.static_mesh_import_data.import_uniform_scale = 1.0
    task.options = opts
    tasks.append(task)

asset_tools.import_asset_tasks(tasks)

for nm in names:
    sm = unreal.EditorAssetLibrary.load_asset(f"{dest_path}/{nm}.{nm}")
    sm.modify()
    old_by_name = {sname: mat for sname, mat in saved_mats[nm]}
    for idx, slot in enumerate(sm.static_materials):
        sname = str(slot.material_slot_name)
        if sname in old_by_name and old_by_name[sname] is not None:
            sm.set_material(idx, old_by_name[sname])
        elif idx < len(saved_mats[nm]) and saved_mats[nm][idx][1] is not None:
            sm.set_material(idx, saved_mats[nm][idx][1])
    sm_sub.remove_collisions(sm)
    bs = sm.get_editor_property("body_setup")
    if bs:
        bs.modify()
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        sm.set_editor_property("body_setup", bs)
    unreal.EditorAssetLibrary.save_loaded_asset(sm, only_if_is_dirty=False)

for a in act_sub.get_all_level_actors():
    if a.get_actor_label() in names and isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        sm = smc.static_mesh
        smc.set_static_mesh(None)
        smc.set_static_mesh(sm)

# Re-capture the 3 SceneCapture2D screenshots at the exact same spots!
CORE_CM = 68040.0
shot_dir = r"D:\SektorC\Screenshots\ge79"
def get_gz(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x,y,50000), unreal.Vector(x,y,-20000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[5].z if (hit and hit.to_tuple()[0]) else 0.0

def capture_shot(filename, cam_loc, look_at):
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = act_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc)
    cap.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(cam_loc, look_at), False)
    comp = cap.capture_component2d
    comp.texture_target = rt
    comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    comp.fov_angle = 75.0
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, shot_dir, filename)
    act_sub.destroy_actor(cap)

gn_in = get_gz(-17000.0, -CORE_CM + 2500.0); gn_out = get_gz(-17000.0, -CORE_CM - 300.0)
capture_shot("01_uebergang_nord.png", unreal.Vector(-16400.0, -CORE_CM + 2500.0, gn_in + 450.0), unreal.Vector(-17000.0, -CORE_CM - 3500.0, gn_out + 120.0))

gw_in = get_gz(-CORE_CM + 2500.0, 4000.0); gw_out = get_gz(-CORE_CM - 300.0, 4000.0)
capture_shot("02_uebergang_west.png", unreal.Vector(-CORE_CM + 2500.0, 4600.0, gw_in + 450.0), unreal.Vector(-CORE_CM - 3500.0, 4000.0, gw_out + 120.0))

ge_in = get_gz(CORE_CM - 2500.0, 37000.0); ge_out = get_gz(CORE_CM + 300.0, 37000.0)
capture_shot("03_uebergang_ost.png", unreal.Vector(CORE_CM - 2500.0, 37600.0, ge_in + 450.0), unreal.Vector(CORE_CM + 3500.0, 37000.0, ge_out + 120.0))

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
dm = len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
print(f"SKIRT REIMPORT + SHOTS DONE! DIRTY: content={dc}, maps={dm}")
