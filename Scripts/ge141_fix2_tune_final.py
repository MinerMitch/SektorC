import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

for path, vals in [
    ('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich', {
        'BaseOpacity': 0.84,
        'Water Depth': 135.0,
        'Shore Depth': 35.0,
        'Minimum Shore Opacity': 0.25,
        'RefractionIOR': 1.65,
        'RefractionFadeDistance': 6.0,
        'NormalStrength': 2.15,
        'Main Roughness': 0.035,
        'Variant Roughness': 0.070,
        'Reflection Multiply': 1.80,
    }),
    ('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz', {
        'BaseOpacity': 0.83,
        'Water Depth': 120.0,
        'Shore Depth': 28.0,
        'Minimum Shore Opacity': 0.25,
        'RefractionIOR': 1.70,
        'RefractionFadeDistance': 5.0,
        'NormalStrength': 2.25,
        'Main Roughness': 0.040,
        'Variant Roughness': 0.075,
        'Reflection Multiply': 1.75,
    }),
]:
    mi = unreal.load_asset(path)
    for k, v in vals.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    mel.update_material_instance(mi)
    eal.save_asset(path, only_if_is_dirty=False)
    print("TUNED:", path)
