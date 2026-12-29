
import unreal, json, os

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

in_pie = bool(les.get_game_world())
ed_w = les.get_editor_world()
gm_w = les.get_game_world()
print(f"IN_PIE={in_pie} | ED_WORLD={ed_w.get_name() if ed_w else None} | GM_WORLD={gm_w.get_name() if gm_w else None}")

# Helper: find StaticMesh asset either via world actors or load_asset
def get_mesh_and_comps(sm_name_target):
    sm_asset = None
    comps = []
    for w in [ed_w, gm_w]:
        if not w: continue
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
            smc = a.static_mesh_component
            if smc and smc.static_mesh and smc.static_mesh.get_name() == sm_name_target:
                sm_asset = smc.static_mesh
                comps.append((w.get_name(), a, smc))
    return sm_asset, comps

def reimport_mesh_preserving_mats(sm_asset, fbx_path):
    # Save exact material slots
    orig_mats = []
    for i in range(64):
        m = sm_asset.get_material(i)
        if m is None:
            break
        orig_mats.append(m)
    print(f"  Reimporting {sm_asset.get_name()} from {fbx_path} (preserving {len(orig_mats)} mats)...")
    pkg_path = os.path.dirname(sm_asset.get_path_name().split(".")[0])
    task = unreal.AssetImportTask()
    task.filename = fbx_path
    task.destination_path = pkg_path
    task.destination_name = sm_asset.get_name()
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

    # Reload and restore materials
    sm_new = unreal.load_object(None, sm_asset.get_path_name()) or sm_asset
    for i, m in enumerate(orig_mats):
        sm_new.set_material(i, m)
    print(f"  Restored {len(orig_mats)} material slots on {sm_new.get_name()}")
    return sm_new

def configure_exact_collision(sm_asset, comps, slope_deg=54.0):
    sm_asset.modify()
    # 1. Disable Nanite so Complex-as-Simple uses 100% full-resolution triangles (zero Nanite fallback holes!)
    ns = sm_asset.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", False)
    sm_asset.set_editor_property("nanite_settings", ns)
    # 2. Set Complex-as-Simple on BodySetup
    bs = sm_asset.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    sm_asset.set_editor_property("body_setup", bs)
    # 3. Rebuild static mesh + collision data
    if sm_sub and hasattr(sm_sub, "set_nanite_settings"):
        sm_sub.set_nanite_settings(sm_asset, ns, True)
    elif sm_sub:
        try:
            sm_sub.set_lod_build_settings(sm_asset, 0, sm_sub.get_lod_build_settings(sm_asset, 0))
        except Exception as e:
            print("  lod_build warn:", e)
    # Force body setup physics rebuild
    try:
        bs.create_physics_meshes()
    except Exception:
        pass

    # 4. Update all StaticMeshComponents (both editor world and PIE world if active!)
    wso = unreal.WalkableSlopeOverride()
    wso.walkable_slope_behavior = unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE
    wso.walkable_slope_angle = slope_deg
    for wname, a, smc in comps:
        smc.modify()
        smc.set_static_mesh(sm_asset)
        smc.set_collision_profile_name("BlockAll")
        smc.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        smc.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_YES)
        smc.set_walkable_slope_override(wso)
        smc.recreate_physics_state()
        print(f"  Updated component on {a.get_actor_label()} in {wname}: Nanite=OFF, CTF=COMPLEX_AS_SIMPLE, Slope={slope_deg}deg")

modified_assets = []

# A. SM_Gebaeude_v6_Daecher: reimport fixed UVs + disable Nanite + exact collision + 54 deg walkable slope
sm_daecher, comps_daecher = get_mesh_and_comps("SM_Gebaeude_v6_Daecher")
if sm_daecher:
    sm_daecher = reimport_mesh_preserving_mats(sm_daecher, r"D:\SektorC\Assets\Gebaeude_v6_Fix\SM_Gebaeude_v6_Daecher.fbx")
    configure_exact_collision(sm_daecher, comps_daecher, slope_deg=54.0)
    modified_assets.append(sm_daecher)

# B. SM_Gebaeude_v6_Fassaden_Sockel: disable Nanite + exact collision for house entrance stairs + 52 deg walkable slope
sm_fass, comps_fass = get_mesh_and_comps("SM_Gebaeude_v6_Fassaden_Sockel")
if sm_fass:
    configure_exact_collision(sm_fass, comps_fass, slope_deg=52.0)
    modified_assets.append(sm_fass)

# C. SM_Landmark_Schlossschule: reimport fixed roof UVs + ensure exact collision + 54 deg walkable slope (Freitreppe + roof)
sm_schule, comps_schule = get_mesh_and_comps("SM_Landmark_Schlossschule")
if sm_schule:
    sm_schule = reimport_mesh_preserving_mats(sm_schule, r"D:\SektorC\Assets\Gebaeude_v6_Fix\SM_Landmark_Schlossschule.fbx")
    configure_exact_collision(sm_schule, comps_schule, slope_deg=54.0)
    modified_assets.append(sm_schule)

# D. SM_Strassen_Buergersteige_v6: ensure 52 deg walkable slope for public stairs/ramps
sm_sw, comps_sw = get_mesh_and_comps("SM_Strassen_Buergersteige_v6")
if sm_sw:
    wso = unreal.WalkableSlopeOverride()
    wso.walkable_slope_behavior = unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE
    wso.walkable_slope_angle = 52.0
    for wname, a, smc in comps_sw:
        smc.modify()
        smc.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_YES)
        smc.set_walkable_slope_override(wso)
        smc.recreate_physics_state()
        print(f"  Updated {a.get_actor_label()} in {wname}: Slope=52.0deg")

# E. POST-FIX LINETRACE VERIFICATION
print("\n=== POST-FIX LINETRACE VERIFICATION ===")
w_test = ed_w or gm_w
pts = json.loads(r'''[
  {
    "kind": "MAT_Dach_Ziegel_Rot",
    "ue_x": -41646.0,
    "ue_y": 1858.7,
    "ue_z": 3552.0,
    "nz": 0.788,
    "area": 8.75
  },
  {
    "kind": "MAT_Dach_Ziegel_Rot",
    "ue_x": -45222.4,
    "ue_y": -29420.3,
    "ue_z": 3004.9,
    "nz": 0.753,
    "area": 18.9
  },
  {
    "kind": "MAT_Dach_Ziegel_Rot",
    "ue_x": -28216.9,
    "ue_y": 16345.6,
    "ue_z": 3520.5,
    "nz": 0.843,
    "area": 42.09
  },
  {
    "kind": "MAT_Dach_Ziegel_Braun",
    "ue_x": -31291.0,
    "ue_y": 9005.5,
    "ue_z": 3709.5,
    "nz": 0.844,
    "area": 47.74
  },
  {
    "kind": "MAT_Dach_Ziegel_Braun",
    "ue_x": -7685.0,
    "ue_y": 47654.5,
    "ue_z": 2190.3,
    "nz": 0.724,
    "area": 6.27
  },
  {
    "kind": "MAT_Dach_Ziegel_Braun",
    "ue_x": -23337.1,
    "ue_y": -49454.3,
    "ue_z": 4065.2,
    "nz": 0.847,
    "area": 3.24
  },
  {
    "kind": "MAT_Dach_Schiefer",
    "ue_x": 7759.3,
    "ue_y": 70193.5,
    "ue_z": 1930.8,
    "nz": 0.903,
    "area": 417.88
  },
  {
    "kind": "MAT_Dach_Schiefer",
    "ue_x": 55852.1,
    "ue_y": 23514.3,
    "ue_z": 1837.2,
    "nz": 0.842,
    "area": 87.83
  },
  {
    "kind": "MAT_Dach_Schiefer",
    "ue_x": -21960.7,
    "ue_y": -36535.3,
    "ue_z": 2300.6,
    "nz": 0.895,
    "area": 6.32
  },
  {
    "kind": "MAT_Dach_Flach_Bitumen",
    "ue_x": -47678.2,
    "ue_y": 51222.7,
    "ue_z": 2571.2,
    "nz": 1.0,
    "area": 17.27
  },
  {
    "kind": "MAT_Dach_Flach_Bitumen",
    "ue_x": 47453.6,
    "ue_y": 54449.9,
    "ue_z": 1150.8,
    "nz": 1.0,
    "area": 5.28
  },
  {
    "kind": "MAT_Dach_Flach_Bitumen",
    "ue_x": 35922.2,
    "ue_y": 15640.5,
    "ue_z": 663.4,
    "nz": 1.0,
    "area": 7.6
  },
  {
    "kind": "MAT_Kamin_Klinker",
    "ue_x": 9148.9,
    "ue_y": 68210.4,
    "ue_z": 2034.2,
    "nz": 1.0,
    "area": 0.18
  },
  {
    "kind": "MAT_Kamin_Klinker",
    "ue_x": 54134.4,
    "ue_y": 10731.4,
    "ue_z": 1666.0,
    "nz": 1.0,
    "area": 0.18
  },
  {
    "kind": "MAT_Kamin_Klinker",
    "ue_x": -28574.2,
    "ue_y": 16598.2,
    "ue_z": 3460.4,
    "nz": 1.0,
    "area": 0.18
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": 10024.0,
    "ue_y": 69348.0,
    "ue_z": 899.2,
    "nz": 1.0,
    "area": 0.36
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": -59782.7,
    "ue_y": 49406.3,
    "ue_z": 772.1,
    "nz": 1.0,
    "area": 0.22
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": 33468.8,
    "ue_y": -5287.3,
    "ue_z": 408.9,
    "nz": 1.0,
    "area": 0.42
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": -40912.2,
    "ue_y": 39822.3,
    "ue_z": 746.1,
    "nz": 1.0,
    "area": 0.21
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": -28747.9,
    "ue_y": 17048.0,
    "ue_z": 2955.8,
    "nz": 1.0,
    "area": 0.29
  }
]''')
ksl = unreal.SystemLibrary
hits_ok = 0
max_err = 0.0
for i, p in enumerate(pts):
    x, y, z = p["ue_x"], p["ue_y"], p["ue_z"]
    start = unreal.Vector(x, y, z + 300.0)
    end   = unreal.Vector(x, y, z - 400.0)
    hr = ksl.line_trace_single(
        w_test, start, end,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hr:
        hit_loc = hr.to_tuple()[4]
        hit_norm = hr.to_tuple()[6]
        hit_actor = hr.to_tuple()[9]
        err = hit_loc.z - z
        if abs(err) < 5.0:
            hits_ok += 1
        max_err = max(max_err, abs(err))
        aname = hit_actor.get_actor_label() if hit_actor else "None"
        print(f"  [{i:02d}] {p['kind']:22s} expZ={z:7.1f} hitZ={hit_loc.z:7.1f} dZ={err:+6.1f}cm normZ={hit_norm.z:.2f} actor={aname}")
    else:
        print(f"  [{i:02d}] {p['kind']:22s} expZ={z:7.1f} MISS!")

print(f"POST-FIX SUMMARY: {hits_ok}/{len(pts)} within 5cm, max_err={max_err:.1f}cm")

# Also test 4 points on SM_Landmark_Schlossschule (roof + Freitreppe)
if comps_schule:
    _, sch_a, _ = comps_schule[0]
    sloc = sch_a.get_actor_location()
    # Test roof (centroid + offsets) and front stairs
    sch_tests = [
        ("Schule_Roof_N", sloc.x, sloc.y - 1200, sloc.z + 2500),
        ("Schule_Roof_S", sloc.x, sloc.y + 1200, sloc.z + 2500),
        ("Schule_Roof_W", sloc.x - 1200, sloc.y, sloc.z + 2500),
        ("Schule_Roof_E", sloc.x + 1200, sloc.y, sloc.z + 2500),
    ]
    sch_hits = 0
    for name, tx, ty, tz in sch_tests:
        hr = ksl.line_trace_single(w_test, unreal.Vector(tx, ty, tz), unreal.Vector(tx, ty, sloc.z - 500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if hr:
            hl = hr.to_tuple()[4]; ha = hr.to_tuple()[9]
            aname = ha.get_actor_label() if ha else "None"
            if "schlossschule" in aname.lower(): sch_hits += 1
            print(f"  [SCH] {name:16s} hitZ={hl.z:7.1f} actor={aname}")
    print(f"SCHLOSSSCHULE_HITS: {sch_hits}/{len(sch_tests)}")

# F. Save if NOT in PIE!
if not in_pie:
    for a in modified_assets:
        eal.save_loaded_asset(a)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print("SAVED_ALL=True (not in PIE)")
else:
    print("SAVED_ALL=False (PIE active - live in Editor/PIE, user should press Esc -> Ctrl+Shift+S)")
