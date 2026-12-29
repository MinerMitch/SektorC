
import unreal, os, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = les.get_editor_world()

# 1. Import T_Schneeflocken_Alpha & SM_VFX_Schneefall_Volumen into /Game/SektorC/VFX
vfx_dir = "/Game/SektorC/VFX"
if not eal.does_directory_exist(vfx_dir):
    eal.make_directory(vfx_dir)

t_tex = unreal.AssetImportTask()
t_tex.filename = r"D:\SektorC\Assets\Winter_VFX\T_Schneeflocken_Alpha.png"
t_tex.destination_path = vfx_dir
t_tex.destination_name = "T_Schneeflocken_Alpha"
t_tex.automated = True
t_tex.replace_existing = True
t_tex.save = True

t_sm = unreal.AssetImportTask()
t_sm.filename = r"D:\SektorC\Assets\Winter_VFX\SM_VFX_Schneefall_Volumen.fbx"
t_sm.destination_path = vfx_dir
t_sm.destination_name = "SM_VFX_Schneefall_Volumen"
t_sm.automated = True
t_sm.replace_existing = True
t_sm.save = True
opts = unreal.FbxImportUI()
opts.import_mesh = True
opts.import_materials = False
opts.import_textures = False
opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
opts.static_mesh_import_data.combine_meshes = True
opts.static_mesh_import_data.auto_generate_collision = False
opts.static_mesh_import_data.build_nanite = False
t_sm.options = opts

tools.import_asset_tasks([t_tex, t_sm])
tex_snow = unreal.load_asset("/Game/SektorC/VFX/T_Schneeflocken_Alpha")
sm_snow  = unreal.load_asset("/Game/SektorC/VFX/SM_VFX_Schneefall_Volumen")
print("Imported VFX:", bool(tex_snow), bool(sm_snow))

# 2. Build M_VFX_Schneefall_Winter (2-layer diagonal falling snow, Translucent Unlit, TwoSided, DepthFade)
mat_path = "/Game/SektorC/VFX/M_VFX_Schneefall_Winter"
if eal.does_asset_exist(mat_path):
    eal.delete_asset(mat_path)
mat_snow = tools.create_asset("M_VFX_Schneefall_Winter", vfx_dir, unreal.Material, unreal.MaterialFactoryNew())
mat_snow.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
mat_snow.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat_snow.set_editor_property("two_sided", True)

# Layer 1 (foreground/medium flakes)
tc1 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureCoordinate, -700, -100)
tc1.set_editor_property("u_tiling", 1.2)
tc1.set_editor_property("v_tiling", 1.2)
pan1 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionPanner, -500, -100)
pan1.set_editor_property("speed_x", 0.04)
pan1.set_editor_property("speed_y", -0.22)
mel.connect_material_expressions(tc1, "", pan1, "Coordinate")
ts1 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureSample, -280, -100)
ts1.set_editor_property("texture", tex_snow)
mel.connect_material_expressions(pan1, "", ts1, "UVs")

# Layer 2 (smaller faster wind-drifted flakes)
tc2 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureCoordinate, -700, 180)
tc2.set_editor_property("u_tiling", 2.1)
tc2.set_editor_property("v_tiling", 1.9)
pan2 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionPanner, -500, 180)
pan2.set_editor_property("speed_x", -0.05)
pan2.set_editor_property("speed_y", -0.34)
mel.connect_material_expressions(tc2, "", pan2, "Coordinate")
ts2 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureSample, -280, 180)
ts2.set_editor_property("texture", tex_snow)
mel.connect_material_expressions(pan2, "", ts2, "UVs")

add_l = mel.create_material_expression(mat_snow, unreal.MaterialExpressionAdd, -40, 40)
mel.connect_material_expressions(ts1, "A", add_l, "A")
mel.connect_material_expressions(ts2, "A", add_l, "B")

c_op = mel.create_material_expression(mat_snow, unreal.MaterialExpressionScalarParameter, -40, 200)
c_op.set_editor_property("parameter_name", "SnowOpacity")
c_op.set_editor_property("default_value", 0.72)
mul_op = mel.create_material_expression(mat_snow, unreal.MaterialExpressionMultiply, 120, 60)
mel.connect_material_expressions(add_l, "", mul_op, "A")
mel.connect_material_expressions(c_op, "", mul_op, "B")

sat_op = mel.create_material_expression(mat_snow, unreal.MaterialExpressionSaturate, 260, 60)
mel.connect_material_expressions(mul_op, "", sat_op, "")

df = mel.create_material_expression(mat_snow, unreal.MaterialExpressionDepthFade, 420, 60)
df.set_editor_property("fade_distance_default", 150.0)
mel.connect_material_expressions(sat_op, "", df, "Opacity")
mel.connect_material_property(df, "", unreal.MaterialProperty.MP_OPACITY)

col = mel.create_material_expression(mat_snow, unreal.MaterialExpressionVectorParameter, 260, -140)
col.set_editor_property("parameter_name", "FlakeColor")
col.set_editor_property("default_value", unreal.LinearColor(0.92, 0.96, 1.0, 1.0))
mel.connect_material_property(col, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

mel.recompile_material(mat_snow)
sm_snow.set_material(0, mat_snow)
print("Built M_VFX_Schneefall_Winter & assigned to SM_VFX_Schneefall_Volumen")

# 3. Remove any previous SC_Schneefall_Winter actors & spawn 4 covering the playable district
for a in list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)):
    if a.get_actor_label().startswith("SC_Schneefall_Winter"):
        eas.destroy_actor(a)

ps_loc = unreal.Vector(-16930.0, -8118.0, 2117.0)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart):
    ps_loc = a.get_actor_location()
    break

zones = [
    ("SC_Schneefall_Winter_Salzstrasse37", ps_loc),
    ("SC_Schneefall_Winter_Schlossschule", unreal.Vector(ps_loc.x + 12000.0, ps_loc.y - 6000.0, ps_loc.z)),
    ("SC_Schneefall_Winter_Schlossberg",   unreal.Vector(ps_loc.x - 11000.0, ps_loc.y + 8000.0, ps_loc.z + 600.0)),
    ("SC_Schneefall_Winter_Promenade",     unreal.Vector(ps_loc.x + 14000.0, ps_loc.y + 11000.0, ps_loc.z - 400.0)),
]
for zname, zloc in zones:
    act = eas.spawn_actor_from_class(unreal.StaticMeshActor, zloc, unreal.Rotator(0, 0, 0))
    act.set_actor_label(zname)
    act.set_folder_path("05_Winter_Schneefall")
    smc = act.static_mesh_component
    smc.set_static_mesh(sm_snow)
    smc.set_material(0, mat_snow)
    smc.set_collision_profile_name("NoCollision")
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_cast_shadow(False)
    print(f"  Spawned {zname} at ({zloc.x:.0f}, {zloc.y:.0f}, {zloc.z:.0f})")

# 4. Save all dirty packages & check dirty count
saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_cnt = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print(f"SAVED={saved} | dirty_maps={len(dirty_maps)} | dirty_content={len(dirty_cnt)} | elapsed={time.time()-t0:.1f}s")

# 5. Capture 2 verification screenshots from Editor Viewport!
# Shot 1: Street & Roofs near Salzstrasse 37 (elevated 3/4 view showing snow roofs, house edges, street, winter trees, falling snow)
les.set_level_viewport_camera_info(
    unreal.Vector(ps_loc.x - 2400.0, ps_loc.y - 1800.0, ps_loc.z + 1800.0),
    unreal.Rotator(0.0, -24.0, 36.0)
)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"C:\Users\heini\Downloads\ge54_winter_salzstrasse.png")
print("Requested Shot 1: ge54_winter_salzstrasse.png")

