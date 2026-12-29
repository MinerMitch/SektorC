import unreal, os

ASSET_TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary

# 1. Import 4 PCG meshes into /Game/SektorC/PCG/Meshes
mesh_files = [
    (r"D:\SektorC\Assets\PCG_Foliage\SM_PCG_Gras_Lang.obj", "SM_PCG_Gras_Lang"),
    (r"D:\SektorC\Assets\PCG_Foliage\SM_PCG_Gras_Kurz.obj", "SM_PCG_Gras_Kurz"),
    (r"D:\SektorC\Assets\PCG_Foliage\SM_PCG_Wildkraut.obj", "SM_PCG_Wildkraut"),
    (r"D:\SektorC\Assets\PCG_Foliage\SM_PCG_Kiesel_Gruppe.obj", "SM_PCG_Kiesel_Gruppe"),
]

tasks = []
for fpath, name in mesh_files:
    task = unreal.AssetImportTask()
    task.filename = fpath
    task.destination_path = "/Game/SektorC/PCG/Meshes"
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = True
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_textures = False
    opts.import_materials = False
    opts.import_as_skeletal = False
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.import_uniform_scale = 1.0
    opts.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    task.options = opts
    tasks.append(task)

ASSET_TOOLS.import_asset_tasks(tasks)

# Verify orientation, enable Nanite, set NoCollision
imported = {}
for _, name in mesh_files:
    path = f"/Game/SektorC/PCG/Meshes/{name}"
    sm = EAL.load_asset(path)
    if not sm:
        raise RuntimeError(f"Failed to import {path}")
    # Enable Nanite
    ns = sm.get_editor_property("nanite_settings")
    ns.enabled = True
    sm.set_editor_property("nanite_settings", ns)
    # Remove any collision & set NoCollision
    bs = sm.get_editor_property("body_setup")
    if bs:
        ag = bs.get_editor_property("agg_geom")
        ag.set_editor_property("box_elems", [])
        ag.set_editor_property("sphere_elems", [])
        ag.set_editor_property("sphyl_elems", [])
        ag.set_editor_property("convex_elems", [])
        bs.set_editor_property("agg_geom", ag)
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        sm.set_editor_property("body_setup", bs)
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(sm)
    b = sm.get_bounding_box()
    sz = b.max - b.min
    print(f"IMPORTED {name}: tris={sm.get_num_triangles(0)}, size=[{sz.x:.1f}, {sz.y:.1f}, {sz.z:.1f}], minZ={b.min.z:.1f}, maxZ={b.max.z:.1f}, nanite={sm.get_editor_property('nanite_settings').enabled}")
    imported[name] = sm

# 2. Create /Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic
mat_pkg = "/Game/SektorC/PCG/Materials"
mat_name = "M_PCG_Grass_Realistic"
mat_path = f"{mat_pkg}/{mat_name}"

if EAL.does_asset_exist(mat_path):
    mat = EAL.load_asset(mat_path)
    MEL.delete_all_material_expressions(mat)
else:
    mat = ASSET_TOOLS.create_asset(mat_name, mat_pkg, unreal.Material, unreal.MaterialFactoryNew())

mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
mat.set_editor_property("two_sided", True)
mat.set_editor_property("used_with_instanced_static_meshes", True)

# Root & Tip Color VectorParams
p_root = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, -300)
p_root.set_editor_property("parameter_name", "RootColor")
p_root.set_editor_property("default_value", unreal.LinearColor(0.032, 0.068, 0.018, 1.0))

p_tip = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, -100)
p_tip.set_editor_property("parameter_name", "TipColor")
p_tip.set_editor_property("default_value", unreal.LinearColor(0.145, 0.245, 0.055, 1.0))

# UV -> G (V channel: 0 at root, 1 at tip)
uv = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -900, 100)
mask_v = MEL.create_material_expression(mat, unreal.MaterialExpressionComponentMask, -700, 100)
mask_v.set_editor_property("r", False)
mask_v.set_editor_property("g", True)
mask_v.set_editor_property("b", False)
mask_v.set_editor_property("a", False)
MEL.connect_material_expressions(uv, "", mask_v, "")

# Lerp Root -> Tip by UV.V
lerp_rt = MEL.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -500, -150)
MEL.connect_material_expressions(p_root, "", lerp_rt, "A")
MEL.connect_material_expressions(p_tip, "", lerp_rt, "B")
MEL.connect_material_expressions(mask_v, "", lerp_rt, "Alpha")

# PerInstanceRandom variation tint
pir = MEL.create_material_expression(mat, unreal.MaterialExpressionPerInstanceRandom, -900, 300)
p_var_a = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, 420)
p_var_a.set_editor_property("parameter_name", "VariationTintA")
p_var_a.set_editor_property("default_value", unreal.LinearColor(0.82, 0.90, 0.78, 1.0))

p_var_b = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, 620)
p_var_b.set_editor_property("parameter_name", "VariationTintB")
p_var_b.set_editor_property("default_value", unreal.LinearColor(1.18, 1.08, 0.85, 1.0))

lerp_var = MEL.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -500, 350)
MEL.connect_material_expressions(p_var_a, "", lerp_var, "A")
MEL.connect_material_expressions(p_var_b, "", lerp_var, "B")
MEL.connect_material_expressions(pir, "", lerp_var, "Alpha")

# BaseColor = LerpRT * LerpVar
mul_bc = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, -50)
MEL.connect_material_expressions(lerp_rt, "", mul_bc, "A")
MEL.connect_material_expressions(lerp_var, "", mul_bc, "B")
MEL.connect_material_property(mul_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)

# Roughness
p_rough = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -250, 120)
p_rough.set_editor_property("parameter_name", "Roughness")
p_rough.set_editor_property("default_value", 0.58)
MEL.connect_material_property(p_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)

# Subsurface Color (warm sunlit glow through grass)
p_sss = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -500, 560)
p_sss.set_editor_property("parameter_name", "SubsurfaceTint")
p_sss.set_editor_property("default_value", unreal.LinearColor(0.45, 0.55, 0.16, 1.0))
mul_sss = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 300)
MEL.connect_material_expressions(mul_bc, "", mul_sss, "A")
MEL.connect_material_expressions(p_sss, "", mul_sss, "B")
MEL.connect_material_property(mul_sss, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)

# SimpleGrassWind (Engine MaterialFunction) or fallback sine wind
sgw_func = EAL.load_asset("/Engine/Functions/Engine_MaterialFunctions01/WorldPositionOffset/SimpleGrassWind")
if sgw_func:
    p_wint = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 760)
    p_wint.set_editor_property("parameter_name", "WindIntensity")
    p_wint.set_editor_property("default_value", 0.18)

    p_wspd = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 860)
    p_wspd.set_editor_property("parameter_name", "WindSpeed")
    p_wspd.set_editor_property("default_value", 0.35)

    # Mask wind weight by UV.V^2 so roots stay pinned to ground
    pow_v = MEL.create_material_expression(mat, unreal.MaterialExpressionPower, -520, 180)
    pow_v.set_editor_property("const_exponent", 2.0)
    MEL.connect_material_expressions(mask_v, "", pow_v, "Base")

    mf_call = MEL.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, -300, 700)
    mf_call.set_material_function(sgw_func)
    MEL.connect_material_expressions(p_wint, "", mf_call, "WindIntensity")
    MEL.connect_material_expressions(pow_v, "", mf_call, "WindWeight")
    MEL.connect_material_expressions(p_wspd, "", mf_call, "WindSpeed")
    MEL.connect_material_property(mf_call, "Result", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    print("CONNECTED SimpleGrassWind!")
else:
    print("SimpleGrassWind not found, skipping WPO")

MEL.recompile_material(mat)
EAL.save_asset(mat_path)

# 3. Create Material Instances: MI_PCG_Gras_Sommer & MI_PCG_Wildkraut
def make_mi(mi_name, vec_params, scalar_params):
    mi_path = f"{mat_pkg}/{mi_name}"
    if EAL.does_asset_exist(mi_path):
        mi = EAL.load_asset(mi_path)
    else:
        mi = ASSET_TOOLS.create_asset(mi_name, mat_pkg, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, mat)
    for k, v in vec_params.items():
        MEL.set_material_instance_vector_parameter_value(mi, k, v)
    for k, v in scalar_params.items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    MEL.update_material_instance(mi)
    EAL.save_asset(mi_path)
    return mi

mi_gras = make_mi("MI_PCG_Gras_Sommer", {
    "RootColor": unreal.LinearColor(0.028, 0.062, 0.015, 1.0),
    "TipColor": unreal.LinearColor(0.155, 0.240, 0.058, 1.0),
    "VariationTintA": unreal.LinearColor(0.80, 0.90, 0.78, 1.0),
    "VariationTintB": unreal.LinearColor(1.22, 1.10, 0.84, 1.0),
    "SubsurfaceTint": unreal.LinearColor(0.55, 0.65, 0.20, 1.0),
}, {"Roughness": 0.56, "WindIntensity": 0.16, "WindSpeed": 0.35})

mi_wild = make_mi("MI_PCG_Wildkraut", {
    "RootColor": unreal.LinearColor(0.020, 0.052, 0.014, 1.0),
    "TipColor": unreal.LinearColor(0.095, 0.185, 0.045, 1.0),
    "VariationTintA": unreal.LinearColor(0.82, 0.88, 0.80, 1.0),
    "VariationTintB": unreal.LinearColor(1.15, 1.08, 0.88, 1.0),
    "SubsurfaceTint": unreal.LinearColor(0.45, 0.58, 0.18, 1.0),
}, {"Roughness": 0.50, "WindIntensity": 0.12, "WindSpeed": 0.28})

mi_kies = EAL.load_asset("/Game/SektorC/Materials/Environment/MI_Env_Wege")
if not mi_kies:
    print("WARN: MI_Env_Wege not found!")

# Assign materials to meshes & save
assignments = {
    "SM_PCG_Gras_Lang": mi_gras,
    "SM_PCG_Gras_Kurz": mi_gras,
    "SM_PCG_Wildkraut": mi_wild,
    "SM_PCG_Kiesel_Gruppe": mi_kies,
}
for name, m_obj in assignments.items():
    sm = imported[name]
    if m_obj:
        sm.set_material(0, m_obj)
    EAL.save_asset(f"/Game/SektorC/PCG/Meshes/{name}")
    print(f"ASSIGNED {name} -> {m_obj.get_name() if m_obj else None}")

print("STEP2_DONE")


