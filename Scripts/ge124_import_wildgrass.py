import unreal, os

src_dir = "D:/Epic Games/Wild Grass-50d9a417/wild_grass_vlkhcbxia_high"
dst_pkg = "/Game/SektorC/UE5_AAA_Upgrade/Grass/WildGrass"
if not unreal.EditorAssetLibrary.does_directory_exist(dst_pkg):
    unreal.EditorAssetLibrary.make_directory(dst_pkg)

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

def import_file(src_path, dest_path, dest_name, is_mesh=False):
    full_asset = f"{dest_path}/{dest_name}"
    if unreal.EditorAssetLibrary.does_asset_exist(full_asset):
        return unreal.load_asset(full_asset)
    task = unreal.AssetImportTask()
    task.filename = src_path
    task.destination_path = dest_path
    task.destination_name = dest_name
    task.automated = True
    task.replace_existing = True
    task.save = True
    if is_mesh:
        opts = unreal.FbxImportUI()
        opts.import_mesh = True
        opts.import_textures = False
        opts.import_materials = False
        opts.import_as_skeletal = False
        opts.static_mesh_import_data.combine_meshes = True
        opts.static_mesh_import_data.auto_generate_collision = False
        task.options = opts
    asset_tools.import_asset_tasks([task])
    return unreal.load_asset(full_asset)

# 1. Import 5 PBR textures & cap to 512 px for RTX 3060 6 GB VRAM
tex_files = [
    ("Wild_Grass_vlkhcbxia_High_4K_BaseColor.jpg", "T_MS_WildGrass_D", False),
    ("Wild_Grass_vlkhcbxia_High_4K_Normal.jpg", "T_MS_WildGrass_N", True),
    ("Wild_Grass_vlkhcbxia_High_4K_Roughness.jpg", "T_MS_WildGrass_R", False),
    ("Wild_Grass_vlkhcbxia_High_4K_Opacity.jpg", "T_MS_WildGrass_O", False),
    ("Wild_Grass_vlkhcbxia_High_4K_AO.jpg", "T_MS_WildGrass_AO", False),
]
tex_map = {}
for fname, aname, is_norm in tex_files:
    t = import_file(f"{src_dir}/{fname}", dst_pkg, aname, is_mesh=False)
    if t:
        t.set_editor_property("max_texture_size", 512)
        if is_norm:
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("srgb", False)
        elif aname.endswith(("_R", "_O", "_AO")):
            t.set_editor_property("srgb", False)
        unreal.EditorAssetLibrary.save_loaded_asset(t, only_if_is_dirty=False)
        tex_map[aname] = t
print("IMPORTED_TEXTURES:", list(tex_map.keys()))

# 2. Import Wild Grass VarA_LOD0 mesh
mesh = import_file(f"{src_dir}/Wild_Grass_vlkhcbxia_High_vlkhcbxia_VarA_LOD0.fbx", dst_pkg, "SM_MS_WildGrass_VarA", is_mesh=True)
print("IMPORTED_MESH:", mesh.get_path_name() if mesh else None)

# 3. Build Masked Two-Sided Foliage Material M_Megascans_WildGrass
mat_path = f"{dst_pkg}/M_Megascans_WildGrass"
if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
    mat = unreal.load_asset(mat_path)
else:
    mat = asset_tools.create_asset("M_Megascans_WildGrass", dst_pkg, unreal.Material, unreal.MaterialFactoryNew())

mel = unreal.MaterialEditingLibrary
mel.delete_all_material_expressions(mat)
mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
mat.set_editor_property("two_sided", True)
mat.set_editor_property("opacity_mask_clip_value", 0.35)

# BaseColor * AO -> BaseColor + SubsurfaceColor
t_d = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -600, -250)
t_d.texture = tex_map["T_MS_WildGrass_D"]
t_ao = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -600, 0)
t_ao.texture = tex_map["T_MS_WildGrass_AO"]
t_ao.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR

mul_bc = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -300, -180)
mel.connect_material_expressions(t_d, "RGB", mul_bc, "A")
mel.connect_material_expressions(t_ao, "RGB", mul_bc, "B")
mel.connect_material_property(mul_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)

# Subsurface color (slightly brighter green leaf translucency)
sss_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -300, -20)
sss_c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, 120)
sss_c.r = 0.45
mel.connect_material_expressions(t_d, "RGB", sss_mul, "A")
mel.connect_material_expressions(sss_c, "", sss_mul, "B")
mel.connect_material_property(sss_mul, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)

# Opacity Mask
t_o = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -600, 220)
t_o.texture = tex_map["T_MS_WildGrass_O"]
t_o.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
mel.connect_material_property(t_o, "R", unreal.MaterialProperty.MP_OPACITY_MASK)

# Roughness
t_r = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -600, 440)
t_r.texture = tex_map["T_MS_WildGrass_R"]
t_r.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
mel.connect_material_property(t_r, "R", unreal.MaterialProperty.MP_ROUGHNESS)

# Normal
t_n = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -600, 660)
t_n.texture = tex_map["T_MS_WildGrass_N"]
t_n.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
mel.connect_material_property(t_n, "RGB", unreal.MaterialProperty.MP_NORMAL)

mel.recompile_material(mat)
unreal.EditorAssetLibrary.save_loaded_asset(mat, only_if_is_dirty=False)
print("BUILT_MATERIAL:", mat.get_path_name())

# 4. Assign material to mesh & disable collision for fast grass rendering
if mesh:
    mesh.set_material(0, mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False)

# 5. Upgrade HISM_GE123_Roadside_Verge_Grass (35,000 instances!) in L_Schlossberg to SM_MS_WildGrass_VarA
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
upgraded_inst = 0
for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() == "HISM_GE123_Roadside_Verge_Grass":
        for h in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            h.set_static_mesh(mesh)
            h.set_material(0, mat)
            h.set_cast_shadow(False)
            upgraded_inst += h.get_instance_count()
print("UPGRADED_ROADSIDE_GRASS_INSTANCES:", upgraded_inst)

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("SAVED_WILD_GRASS_UPGRADE")