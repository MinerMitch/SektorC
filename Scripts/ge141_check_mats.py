import unreal, json

def dump_mat(path):
    m = unreal.load_asset(path)
    if not m:
        print("MISSING:", path)
        return
    base = m.get_base_material() if hasattr(m, 'get_base_material') else m
    mel = unreal.MaterialEditingLibrary
    scalars = []
    vectors = []
    textures = []
    if isinstance(m, unreal.Material):
        for n in mel.get_scalar_parameter_names(m):
            scalars.append((str(n), round(mel.get_material_default_scalar_parameter_value(m, n), 4)))
        for n in mel.get_vector_parameter_names(m):
            v = mel.get_material_default_vector_parameter_value(m, n)
            vectors.append((str(n), [round(v.r,3), round(v.g,3), round(v.b,3), round(v.a,3)]))
        for n in mel.get_texture_parameter_names(m):
            t = mel.get_material_default_texture_parameter_value(m, n)
            textures.append((str(n), t.get_name() if t else None))
    elif isinstance(m, unreal.MaterialInstanceConstant):
        for n in mel.get_scalar_parameter_names(base):
            scalars.append((str(n), round(mel.get_material_instance_scalar_parameter_value(m, n), 4)))
    print(f"=== MAT {path} (class={m.get_class().get_name()}, blend={base.get_editor_property('blend_mode')}, two_sided={base.get_editor_property('two_sided')}) ===")
    print("  SCALARS:", scalars[:30])
    print("  VECTORS:", vectors[:15])
    print("  TEXTURES:", textures[:15])

for p in [
    '/Game/WaterMaterials/Materials/M_Lake',
    '/Game/WaterMaterials/Materials/M_Lake_Cheaper',
    '/Game/WaterMaterials/Materials/M_River',
    '/Game/WaterMaterials/Materials/M_River_Cheaper',
    '/Game/WaterPlane/Translucent_Water/M_Lake_Water',
    '/Game/WaterPlane/Opaque_Water/M_Water_01',
    '/Game/WaterPlane/Opaque_Water/M_Water_02',
    '/Game/SektorC/Materials/Sommer_v1/M_Wasser_Sommer_v1',
]:
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        dump_mat(p)

# Also check meshes in WaterPlane and WaterMaterials
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for root in ['/Game/WaterPlane', '/Game/WaterMaterials']:
    for ad in ar.get_assets_by_path(root, recursive=True):
        if str(ad.asset_class_path.asset_name) in ('StaticMesh', 'Blueprint', 'Material', 'MaterialInstanceConstant'):
            if root == '/Game/WaterPlane':
                print("  WP_ASSET:", ad.asset_class_path.asset_name, ad.package_name)
