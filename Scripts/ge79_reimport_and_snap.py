
import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

names = [
    "SM_Gelaende_West", "SM_Gelaende_Ost", "SM_Gelaende_Nord", "SM_Gelaende_NordWest", "SM_Gelaende_NordOst_Lulatsch",
    "SM_Strassen_West", "SM_Strassen_Ost", "SM_Strassen_Nord", "SM_Strassen_NordWest", "SM_Strassen_NordOst_Lulatsch",
]

fbx_dir = r"D:\SektorC\Assets\Erweiterung_NWO\models"
dest_path = "/Game/SektorC/Map/Erweiterung_NWO/Meshes"

# Save existing material assignments before reimport
saved_mats = {}
for nm in names:
    ap = f"{dest_path}/{nm}.{nm}"
    sm = unreal.EditorAssetLibrary.load_asset(ap)
    if sm:
        mats = []
        for idx, slot in enumerate(sm.static_materials):
            mats.append((str(slot.material_slot_name), slot.material_interface))
        saved_mats[nm] = mats

# Build batch import tasks
tasks = []
for nm in names:
    fbx_file = os.path.join(fbx_dir, f"{nm}.fbx")
    task = unreal.AssetImportTask()
    task.filename = fbx_file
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
    sdata = opts.static_mesh_import_data
    sdata.combine_meshes = True
    sdata.auto_generate_collision = False
    sdata.generate_lightmap_u_vs = False
    sdata.import_uniform_scale = 1.0
    task.options = opts
    tasks.append(task)

asset_tools.import_asset_tasks(tasks)
print(f"Re-imported {len(tasks)} FBX meshes in-place.")

# Restore exact materials & enforce remove_collisions + CTF_USE_COMPLEX_AS_SIMPLE on ALL 17 NWO meshes
all_mesh_paths = sorted(unreal.EditorAssetLibrary.list_assets(dest_path, recursive=True))
for ap in all_mesh_paths:
    sm = unreal.EditorAssetLibrary.load_asset(ap)
    if not isinstance(sm, unreal.StaticMesh):
        continue
    nm = ap.split("/")[-1].split(".")[0]
    sm.modify()
    if nm in saved_mats:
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

# Refresh StaticMeshComponents on NWO actors + set NWO snowbanks to NoCollision (matching core HISM_Schneewall_Bordstein)
all_actors = act_sub.get_all_level_actors()
refreshed = 0
snow_fixed = 0
hism_actors = []
for a in all_actors:
    folder = str(a.get_folder_path())
    lbl = a.get_actor_label()
    if "Erweiterung_NWO" in folder:
        if isinstance(a, unreal.StaticMeshActor):
            smc = a.static_mesh_component
            if smc and smc.static_mesh:
                sm = smc.static_mesh
                smc.set_static_mesh(None)
                smc.set_static_mesh(sm)
                refreshed += 1
        for hc in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            if "Schneewall" in lbl:
                hc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                snow_fixed += 1
            hism_actors.append((lbl, hc))

print(f"Refreshed {refreshed} NWO StaticMeshActors, set {snow_fixed} NWO snowbank HISMs to NoCollision.")

# Re-snap HISM instances within 40m (4000 cm) of the West/Ost/Nord border to updated terrain/road Z
CORE_CM = 68040.0
BAND_CM = 4000.0
snapped_instances = 0

def get_surface_z(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        world,
        unreal.Vector(x, y, 50000.0),
        unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True,
        [],
        unreal.DrawDebugTrace.NONE,
        True
    )
    if hits:
        for h in hits:
            d = h.to_tuple()
            act = d[9]
            if act:
                lbl = act.get_actor_label()
                cls = act.get_class().get_name()
                if cls == "Landscape" or lbl.startswith("SM_Gelaende_") or lbl.startswith("SM_Strassen_"):
                    return d[5].z
    return None

for lbl, hc in hism_actors:
    cnt = hc.get_instance_count()
    if cnt == 0:
        continue
    changed_this = 0
    for i in range(cnt):
        xf = hc.get_instance_transform(i, world_space=True)
        loc = xf.translation
        x, y = loc.x, loc.y
        near_w = (-CORE_CM - BAND_CM <= x <= -CORE_CM + 500) and (-CORE_CM - BAND_CM <= y <= CORE_CM + 500)
        near_e = (CORE_CM - 500 <= x <= CORE_CM + BAND_CM) and (-CORE_CM - BAND_CM <= y <= CORE_CM + 500)
        near_n = (-CORE_CM - BAND_CM <= x <= CORE_CM + BAND_CM) and (-CORE_CM - BAND_CM <= y <= -CORE_CM + 500)
        if near_w or near_e or near_n:
            sz = get_surface_z(x, y)
            if sz is not None and abs(sz - loc.z) > 2.0 and abs(sz - loc.z) < 250.0:
                xf.translation = unreal.Vector(x, y, sz)
                hc.update_instance_transform(i, xf, world_space=True, mark_render_state_dirty=False, teleport=True)
                changed_this += 1
                snapped_instances += 1
    if changed_this > 0:
        hc.mark_render_state_dirty()

print(f"Re-snapped {snapped_instances} NWO HISM instances in 40m border strip.")

# Save level and all dirty assets
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("Saved all dirty packages and L_Schlossberg.")
