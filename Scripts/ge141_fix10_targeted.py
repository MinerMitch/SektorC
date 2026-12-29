import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# Clean any leftover PIE / tick callbacks first
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
unreal.unregister_tick_callbacks_for_module("__main__")
if les.is_in_play_in_editor():
    les.editor_request_end_play()

M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)

# 1. Fix MP_OPACITY cleanly: Multiply(BaseOpacity, DepthFade(FadeDistance=ShoreFadeDistance))
p_base_op = None
p_shore = None
for e in mel.get_material_expressions(m):
    if isinstance(e, unreal.MaterialExpressionScalarParameter):
        nm = str(e.get_editor_property('parameter_name'))
        if nm == 'BaseOpacity': p_base_op = e
        elif nm == 'ShoreFadeDistance': p_shore = e

df_op = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 680, 520)
mel.connect_material_expressions(p_shore, '', df_op, 'FadeDistance')

mul_op = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 860, 500)
mel.connect_material_expressions(p_base_op, '', mul_op, 'A')
mel.connect_material_expressions(df_op, '', mul_op, 'B')
mel.connect_material_property(mul_op, '', unreal.MaterialProperty.MP_OPACITY)

# Verify refraction mode & normal strength
m.set_editor_property('two_sided', False)
m.set_editor_property('tangent_space_normal', False)
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

op_node = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY)
print("MP_OPACITY_OK:", op_node.get_name(), [x.get_name() if x else None for x in mel.get_inputs_for_material_expression(m, op_node)])

# 2. Tune Material Instances: strong 3D wave normals + rich water color (0.80/0.83) + visible refraction
LAKE_MI  = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
RIVER_MI = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
lake_mi  = unreal.load_asset(LAKE_MI)
river_mi = unreal.load_asset(RIVER_MI)

lake_scalars = {
    'NormalStrength':         5.80,
    'WaterRoughness':         0.08,
    'WaterSpecular':          0.42,
    'BaseOpacity':            0.80,
    'ShoreFadeDistance':      48.0,
    'ColorDepthDistance':     150.0,
    'RefractionIOR':          1.65,
    'RefractionFadeDistance': 2.0,
}
river_scalars = {
    'NormalStrength':         6.20,
    'WaterRoughness':         0.09,
    'WaterSpecular':          0.40,
    'BaseOpacity':            0.83,
    'ShoreFadeDistance':      40.0,
    'ColorDepthDistance':     130.0,
    'RefractionIOR':          1.75,
    'RefractionFadeDistance': 2.0,
}
for k, v in lake_scalars.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
for k, v in river_scalars.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)

mel.set_material_instance_vector_parameter_value(lake_mi,  'ShallowColor', unreal.LinearColor(0.045, 0.105, 0.095, 1.0))
mel.set_material_instance_vector_parameter_value(lake_mi,  'DeepColor',    unreal.LinearColor(0.012, 0.042, 0.055, 1.0))
mel.set_material_instance_vector_parameter_value(river_mi, 'ShallowColor', unreal.LinearColor(0.055, 0.098, 0.085, 1.0))
mel.set_material_instance_vector_parameter_value(river_mi, 'DeepColor',    unreal.LinearColor(0.018, 0.048, 0.052, 1.0))

mel.update_material_instance(lake_mi)
mel.update_material_instance(river_mi)
eal.save_asset(LAKE_MI, only_if_is_dirty=False)
eal.save_asset(RIVER_MI, only_if_is_dirty=False)
les.save_current_level()
print("FIX10_TARGETED_SAVED_OK")
