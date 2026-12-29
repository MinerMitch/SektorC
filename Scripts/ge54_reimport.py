
import unreal, os, time

t0 = time.time()
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
w = les.get_editor_world()

def find_sm_and_comps(sm_name):
    sm_asset = None
    comps = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        if smc and smc.static_mesh and smc.static_mesh.get_name() == sm_name:
            sm_asset = smc.static_mesh
            comps.append((a, smc))
    return sm_asset, comps

def reimport_mesh(sm_name, fbx_path, enforce_collision=False, slope_deg=52.0):
    sm_asset, comps = find_sm_and_comps(sm_name)
    if not sm_asset:
        print(f"ERROR: {sm_name} not found in world!")
        return
    orig_mats = []
    for i in range(64):
        m = sm_asset.get_material(i)
        if m is None: break
        orig_mats.append(m)

    # Record component overrides too
    comp_mats = []
    for a, smc in comps:
        cm = [smc.get_material(i) for i in range(smc.get_num_materials())]
        comp_mats.append((a, smc, cm))

    print(f"Reimporting {sm_name} ({len(orig_mats)} mats) from {fbx_path}...")
    pkg_path = os.path.dirname(sm_asset.get_path_name().split(".")[0])
    task = unreal.AssetImportTask()
    task.filename = fbx_path
    task.destination_path = pkg_path
    task.destination_name = sm_name
    task.automated = True
    task.replace_existing = True
    task.save = False

    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_materials = False
    opts.import_textures = False
    opts.import_as_skeletal = False
    opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.build_nanite = False
    opts.static_mesh_import_data.generate_lightmap_u_vs = False
    task.options = opts
    tools.import_asset_tasks([task])

    sm_new = unreal.load_object(None, sm_asset.get_path_name()) or sm_asset
    for i, m in enumerate(orig_mats):
        sm_new.set_material(i, m)

    # Ensure Nanite OFF on Daecher & Fassaden_Sockel
    if enforce_collision:
        ns = sm_new.get_editor_property("nanite_settings")
        ns.enabled = False
        sm_new.set_editor_property("nanite_settings", ns)
        bs = sm_new.get_editor_property("body_setup")
        if bs:
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            w_ov = bs.get_editor_property("walkable_slope_override")
            w_ov.walkable_slope_behavior = unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE
            w_ov.walkable_slope_angle = slope_deg
            bs.set_editor_property("walkable_slope_override", w_ov)
            pass
        pass
        for a, smc, cm in comp_mats:
            smc.set_collision_profile_name("BlockAll")
            smc.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
            w_ov2 = unreal.WalkableSlopeOverride(unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE, slope_deg)
            smc.set_walkable_slope_override(w_ov2)
            for i, m in enumerate(cm):
                if m: smc.set_material(i, m)
            smc.modify(); smc.set_static_mesh(sm_new)
    else:
        pass
        for a, smc, cm in comp_mats:
            for i, m in enumerate(cm):
                if m: smc.set_material(i, m)
    print(f"  DONE {sm_name} ({time.time()-t0:.1f}s)")

base = r"D:\SektorC\Assets\Gebaeude_v6_Fix"
reimport_mesh("SM_Gebaeude_v6_Daecher", os.path.join(base, "SM_Gebaeude_v6_Daecher.fbx"), True, 54.0)
reimport_mesh("SM_Gebaeude_v6_Fassaden_Sockel", os.path.join(base, "SM_Gebaeude_v6_Fassaden_Sockel.fbx"), True, 52.0)
reimport_mesh("SM_Gebaeude_v6_Glas", os.path.join(base, "SM_Gebaeude_v6_Glas.fbx"), False)
reimport_mesh("SM_Gebaeude_v6_Details_Rinnen", os.path.join(base, "SM_Gebaeude_v6_Details_Rinnen.fbx"), False)

# Verify roof & facade collision via LineTrace around Salzstrasse 37 (player start area)
ps = None
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart):
    ps = a.get_actor_location()
    break
print("PlayerStart:", ps)

hits_roof = 0
hits_wall = 0
for dx in range(-4000, 4001, 1000):
    for dy in range(-4000, 4001, 1000):
        start = unreal.Vector(ps.x + dx, ps.y + dy, ps.z + 4000.0)
        end   = unreal.Vector(ps.x + dx, ps.y + dy, ps.z - 2000.0)
        res = unreal.SystemLibrary.line_trace_single(
            w, start, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
            True, [], unreal.DrawDebugTrace.NONE, True
        )
        if res:
            hit_a = res.to_tuple()[9]
            if hit_a:
                nm = hit_a.get_actor_label()
                if "Daecher" in nm: hits_roof += 1
                elif "Fassaden" in nm: hits_wall += 1
print(f"LINETRACE_VERIFY: roof_hits={hits_roof}, facade_hits={hits_wall} (total elapsed {time.time()-t0:.1f}s)")

