import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()

target_dir = '/Game/SektorC/FabWater_GE141'
if not eal.does_directory_exist(target_dir):
    eal.make_directory(target_dir)

def create_or_load_mi(name, parent_path, scalars, vectors):
    full_path = f"{target_dir}/{name}"
    parent = unreal.load_asset(parent_path)
    assert parent is not None, f"Missing parent {parent_path}"
    if eal.does_asset_exist(full_path):
        mi = unreal.load_asset(full_path)
    else:
        factory = unreal.MaterialInstanceConstantFactoryNew()
        mi = at.create_asset(name, target_dir, unreal.MaterialInstanceConstant, factory)
    mel.set_material_instance_parent(mi, parent)
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors.items():
        col = unreal.LinearColor(v[0], v[1], v[2], v[3])
        mel.set_material_instance_vector_parameter_value(mi, k, col)
    mel.update_material_instance(mi)
    eal.save_asset(full_path, only_if_is_dirty=False)
    base = mi.get_base_material()
    print(f"SAVED_MI: {full_path} | parent={parent.get_name()} blend={base.get_editor_property('blend_mode')} two_sided={base.get_editor_property('two_sided')}")
    return mi

# 1. Lake Material Instance (Schlossteich & stehende Gewaesser)
mi_lake = create_or_load_mi(
    'MI_FabWater_Lake_Schlossteich',
    '/Game/WaterMaterials/Materials/M_Lake',
    scalars={
        'Roughness': 0.04,
        'Specular': 0.65,
        'Opacity': 0.68,
        'OpacityDeep': 0.96,
        'FadeDistance': 18.0,
        'Master_Intensity': 0.15,
        'Master_Speed': -0.35,
        'Lake_Speed': 0.65,
        'NormalIntensity': 1.6,
        'WaterNormal_Intensity': 0.18,
        'SubtleNormal_Intensity': 0.06,
        'RoughNormal_Intensity': 0.18,
        'EdgeNormal_Intensity': 0.8,
        'FakeSpec_Intensity': 0.45,
        'Refraction': 0.06,
        'RefractionIndex': 1.05,
        'River_DepthScale': 140.0,
    },
    vectors={
        'Colour': [0.028, 0.082, 0.072, 1.0],
        'ColourDeep': [0.008, 0.028, 0.032, 1.0],
        'LakeCentre': [13230.0, 13162.5, 0.0, 0.0],
    }
)

# 2. River Material Instance (Chemnitz-Fluss & Bachlaeufe)
mi_river = create_or_load_mi(
    'MI_FabWater_River_Chemnitz',
    '/Game/WaterMaterials/Materials/M_River',
    scalars={
        'Roughness': 0.05,
        'Specular': 0.6,
        'Opacity': 0.70,
        'OpacityDeep': 0.96,
        'FadeDistance': 12.0,
        'Master_Intensity': 0.12,
        'Master_Speed': -0.6,
        'River_Speed': 1.25,
        'NormalIntensity': 1.8,
        'WaterNormal_Intensity': 0.18,
        'SubtleNormal_Intensity': 0.07,
        'RoughNormal_Intensity': 0.22,
        'EdgeNormal_Intensity': 1.4,
        'FakeSpec_Intensity': 0.45,
        'Refraction': 0.05,
        'RefractionIndex': 1.08,
        'River_DepthScale': 65.0,
    },
    vectors={
        'Colour': [0.032, 0.088, 0.080, 1.0],
        'ColourDeep': [0.010, 0.032, 0.038, 1.0],
    }
)

# Apply to water actors in L_Schlossberg
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
applied = []
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl == 'SM_Karte_v5_Wasser':
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        smc.set_material(0, mi_lake)   # Slot 0: Wasser (Seen / Schlossteich)
        smc.set_material(1, mi_river)  # Slot 1: Wasser_Bachlaeufe (Fluesse / Chemnitz-Fluss)
        applied.append((lbl, 0, mi_lake.get_path_name()))
        applied.append((lbl, 1, mi_river.get_path_name()))
    elif lbl == 'SM_Leipzig_Wasser_OSM':
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        smc.set_material(0, mi_lake)
        smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        applied.append((lbl, 0, mi_lake.get_path_name() + " (NoCollision)"))

print("APPLIED:", applied)
