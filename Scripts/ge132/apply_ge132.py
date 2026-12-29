import unreal, json, math, os

EAL = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()

DEST = "/Game/SektorC/AutobahnOSMFix_GE132"
EAL.make_directory(DEST)

MAT_MAP = {
    "M_Asphalt_A72_Autobahn_GE113": "/Game/SektorC/PhotoPass2_GE113/Materials/M_Asphalt_A72_Autobahn_GE113",
    "M_A72_Markierung_Weiss":       "/Game/SektorC/Map/Erweiterung_ChemnitzWest/M_A72_Markierung_Weiss",
    "M_A72_Guardrail_PBR":          "/Game/SektorC/Map/Erweiterung_Leipzig/Materials/M_A72_Guardrail_PBR",
    "M_A72_Median_PBR":             "/Game/SektorC/Map/Erweiterung_Leipzig/Materials/M_A72_Median_PBR",
    "M_Bridge_Concrete_PBR":        "/Game/SektorC/Map/Erweiterung_Leipzig/Materials/M_Bridge_Concrete_PBR",
    "M_B95_Asphalt_4Lane_GE116":    "/Game/SektorC/PhotoPass5_GE116/Materials/M_B95_Asphalt_4Lane_GE116",
    "M_GE117_Granite_Curb":         "/Game/SektorC/PhotoPass6_GE117/Materials/M_GE117_Granite_Curb",
    "M_B95_Sidewalk_GE116":         "/Game/SektorC/PhotoPass5_GE116/Materials/M_B95_Sidewalk_GE116",
}
LOADED_MATS = {}
for k, p in MAT_MAP.items():
    m = EAL.load_asset(p)
    if m:
        LOADED_MATS[k] = m
    else:
        print("WARN missing mat:", k, p)

# 2a. Import the 3 OBJ meshes
meshes_to_import = [
    ("SM_KreuzChemnitz_OSM_GE132", "D:/SektorC/Scripts/ge132/meshes/SM_KreuzChemnitz_OSM_GE132.obj"),
    ("SM_A4_Complete_OSM_GE132",   "D:/SektorC/Scripts/ge132/meshes/SM_A4_Complete_OSM_GE132.obj"),
    ("SM_LeipzigerStr_OSM_GE132",  "D:/SektorC/Scripts/ge132/meshes/SM_LeipzigerStr_OSM_GE132.obj"),
]
tasks = []
for name, fpath in meshes_to_import:
    t = unreal.AssetImportTask()
    t.filename = fpath
    t.destination_path = DEST
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = False
    tasks.append(t)

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

# Configure materials & ComplexAsSimple collision on each imported StaticMesh, and spawn/update actor
acts_by_label = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

for name, _ in meshes_to_import:
    apath = f"{DEST}/{name}"
    sm = EAL.load_asset(apath)
    if not sm:
        print("ERROR: failed to load", apath)
        continue
    # Assign exact UE materials by slot name
    slots = sm.static_materials
    for idx, sl in enumerate(slots):
        sname = str(sl.material_slot_name)
        matched = None
        for mk, mv in LOADED_MATS.items():
            if mk in sname:
                matched = mv
                break
        if matched:
            sm.set_material(idx, matched)
        else:
            print(f"  WARN unmatched slot {idx} '{sname}' on {name}")
    # Set Complex-as-Simple collision so cars drive smoothly on exact surface!
    bs = sm.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    sm.modify()
    EAL.save_asset(apath)
    bb = sm.get_bounding_box()
    print(f"IMPORTED {name}: tris={sm.get_num_triangles(0)}, slots={len(slots)}, min=({bb.min.x:.0f},{bb.min.y:.0f},{bb.min.z:.0f}), max=({bb.max.x:.0f},{bb.max.y:.0f},{bb.max.z:.0f})")

    # Spawn or update actor in level
    actor_lbl = "SC_" + name
    if actor_lbl in acts_by_label:
        a = acts_by_label[actor_lbl]
    else:
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        a.set_actor_label(actor_lbl)
    smc = a.static_mesh_component
    smc.set_static_mesh(sm)
    smc.set_collision_profile_name("BlockAll")
    a.set_actor_location(unreal.Vector(0, 0, 0), False, False)
    a.set_actor_rotation(unreal.Rotator(0, 0, 0), False)
    a.set_actor_scale3d(unreal.Vector(1, 1, 1))
    a.set_is_temporarily_hidden_in_editor(False)
    a.set_actor_hidden_in_game(False)
    a.set_actor_enable_collision(True)

# 2b. Hide & disable collision on old fake/schematic road meshes & their floating props
hide_exact = {
    "SC_KreuzChemnitz_Complete_GE126",
    "GE117_SM_Borna_Bridge",
    "GE116_SM_B95_Chunk2_Roehrsdorf_A72",
}
hide_prefixes = (
    "GE117_Bridge_Guardrail",
    "GE117_Bridge_Lamp",
    "GE116_B95_Ampel",
    "GE116_B95_Lamp",
    "GE116_CVAG_BusStop",
    "GE116_Sign_A72",
    "GE116_Sign_B95",
    "GE117_Ampel_borna",
    "GE117_Crosswalk_borna",
    "GE117_Sign_Borna",
)
hidden_cnt = 0
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    do_hide = (lbl in hide_exact) or lbl.startswith(hide_prefixes)
    if lbl.startswith("GE117_CVAG_BusStop") and a.get_actor_location().x < -200000:
        do_hide = True
    if do_hide:
        a.modify()
        a.set_is_temporarily_hidden_in_editor(True)
        a.set_actor_hidden_in_game(True)
        a.set_actor_enable_collision(False)
        hidden_cnt += 1
print("HIDDEN OLD FAKE ROAD ACTORS & PROPS:", hidden_cnt)

# 2c. GeometryScript helpers for non-destructive cutting (original meshes untouched!)
def read_dm(mesh):
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    lod.lod_type = unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL
    r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh, dm, opts, lod)
    return r[0] if isinstance(r, tuple) else dm

def write_dm(dm, dst):
    wopts = unreal.GeometryScriptCopyMeshToAssetOptions()
    wopts.enable_recompute_normals = False
    wopts.enable_recompute_tangents = False
    wlod = unreal.GeometryScriptMeshWriteLOD()
    unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, dst, wopts, wlod, True)
    bs = dst.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    dst.modify()
    EAL.save_asset(dst.get_path_name().split(".")[0])

def dup_mesh(src_mesh, new_name):
    dst_path = f"{DEST}/{new_name}"
    if EAL.does_asset_exist(dst_path):
        EAL.delete_asset(dst_path)
    EAL.duplicate_asset(src_mesh.get_path_name().split(".")[0], dst_path)
    return EAL.load_asset(dst_path)

# Build fast 2D spatial grid of all new OSM road points (A4, A72 Kreuz, Ramps, Leipziger Str NW of -168k)
osm_z = json.load(open("D:/SektorC/Scripts/ge132/osm_terrain_z.json"))
CELL = 2500.0  # 25m grid cells
road_grid = {}
def add_grid_pt(x, y, rad):
    gx, gy = int(x // CELL), int(y // CELL)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            road_grid.setdefault((gx+dx, gy+dy), []).append((x, y, rad))

for w in osm_z["A4"]:
    for x, y, _ in w["pts_z"]:
        if -550000 <= x <= -218000:
            add_grid_pt(x, y, 1100.0)
for w in osm_z["A72"]:
    for x, y, _ in w["pts_z"]:
        if -560000 <= x <= -460000 and -165000 <= y <= -45000:
            add_grid_pt(x, y, 1000.0)
for w in osm_z["motorway_link"]:
    for x, y, _ in w["pts_z"]:
        if math.hypot(x - (-504719), y - (-104756)) < 75000 or math.hypot(x - (-319791), y - (-189521)) < 65000:
            add_grid_pt(x, y, 850.0)
for w in osm_z["Leipziger"]:
    for x, y, _ in w["pts_z"]:
        if -482000 <= x <= -168000:
            add_grid_pt(x, y, 1050.0)

def near_new_road(x, y, extra=0.0):
    pts = road_grid.get((int(x // CELL), int(y // CELL)))
    if not pts: return False
    for px, py, rad in pts:
        r = rad + extra
        if (x - px)**2 + (y - py)**2 <= r * r:
            return True
    return False

# Trim GE118_LeipzigerStr_Asphalt_Ribbon at X < -168000
if "GE118_LeipzigerStr_Asphalt_Ribbon" in acts_by_label:
    a = acts_by_label["GE118_LeipzigerStr_Asphalt_Ribbon"]
    smc = a.static_mesh_component
    src = smc.static_mesh
    dm = read_dm(src)
    xf = smc.get_world_transform()
    del_tris = []
    for tid in range(dm.get_triangle_count()):
        ok, p0, p1, p2 = unreal.GeometryScript_MeshQueries.get_triangle_positions(dm, tid)
        if not ok: continue
        cx = (p0.x + p1.x + p2.x) / 3.0
        cy = (p0.y + p1.y + p2.y) / 3.0
        cz = (p0.z + p1.z + p2.z) / 3.0
        wp = unreal.MathLibrary.transform_location(xf, unreal.Vector(cx, cy, cz))
        if wp.x < -168000.0:
            del_tris.append(tid)
    if del_tris:
        dst = dup_mesh(src, "SM_GE132_GE118_LeipzigerStr_Trimmed")
        il = unreal.GeometryScript_List.convert_array_to_index_list(del_tris, unreal.GeometryScriptIndexType.TRIANGLE)
        if isinstance(il, tuple): il = il[0]
        unreal.GeometryScript_MeshEdits.delete_triangles_from_mesh(dm, il)
        write_dm(dm, dst)
        a.modify(); smc.modify()
        smc.set_static_mesh(dst)
        print(f"TRIMMED GE118_LeipzigerStr_Asphalt_Ribbon: deleted {len(del_tris)} tris")

# Cut overlapping triangles from SM_ChemnitzCenter_Parkplatz_Strassen, CRO_ChemnitzWest_Roads, SM_Strassen_Chemnitz_West
for lbl, new_name, extra_m in [
    ("SM_ChemnitzCenter_Parkplatz_Strassen", "SM_GE132_ChemnitzCenter_Parkplatz_Cut", 300.0),
    ("CRO_ChemnitzWest_Roads",               "SM_GE132_CRO_ChemnitzWest_Roads_Cut",   200.0),
    ("SM_Strassen_Chemnitz_West",            "SM_GE132_SM_Strassen_Chemnitz_West_Cut",200.0),
]:
    if lbl not in acts_by_label:
        print("SKIP missing:", lbl)
        continue
    a = acts_by_label[lbl]
    smc = a.static_mesh_component
    src = smc.static_mesh
    dm = read_dm(src)
    xf = smc.get_world_transform()
    del_tris = []
    nt = dm.get_triangle_count()
    for tid in range(nt):
        ok, p0, p1, p2 = unreal.GeometryScript_MeshQueries.get_triangle_positions(dm, tid)
        if not ok: continue
        cx = (p0.x + p1.x + p2.x) / 3.0
        cy = (p0.y + p1.y + p2.y) / 3.0
        cz = (p0.z + p1.z + p2.z) / 3.0
        wp = unreal.MathLibrary.transform_location(xf, unreal.Vector(cx, cy, cz))
        if near_new_road(wp.x, wp.y, extra_m):
            del_tris.append(tid)
    if del_tris:
        dst = dup_mesh(src, new_name)
        il = unreal.GeometryScript_List.convert_array_to_index_list(del_tris, unreal.GeometryScriptIndexType.TRIANGLE)
        if isinstance(il, tuple): il = il[0]
        unreal.GeometryScript_MeshEdits.delete_triangles_from_mesh(dm, il)
        write_dm(dm, dst)
        a.modify(); smc.modify()
        smc.set_static_mesh(dst)
        print(f"CUT {lbl}: deleted {len(del_tris)}/{nt} tris -> {new_name}")
    else:
        print(f"CUT {lbl}: 0 overlapping tris")

# 2d. Clean HISM tree/bush/ampel/lamp instances on or within 4m of any new OSM carriageway/ramp
hism_removed = 0
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    if not comps: continue
    for c in comps:
        cnt = c.get_instance_count()
        if cnt == 0: continue
        to_rm = []
        for idx in range(cnt):
            xf = c.get_instance_transform(idx, True)
            p = xf.translation
            if -565000 <= p.x <= -165000 and -280000 <= p.y <= -40000:
                if near_new_road(p.x, p.y, 400.0):
                    to_rm.append(idx)
        if to_rm:
            c.modify()
            for idx in reversed(to_rm):
                c.remove_instance(idx)
            hism_removed += len(to_rm)
            print(f"  HISM cleaned {lbl}: removed {len(to_rm)} instances")
print("TOTAL HISM INSTANCES REMOVED FROM ROADWAYS:", hism_removed)
print("APPLY GE132 COMPLETE!")
