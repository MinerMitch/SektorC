import unreal, math

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

ORIG_M = '/Game/WaterPlane/Translucent/Materials/M_TranslucentWater'
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
if eal.does_asset_exist(M_PATH):
    eal.delete_asset(M_PATH)
eal.duplicate_asset(ORIG_M, M_PATH)
m = unreal.load_asset(M_PATH)

m.set_editor_property('two_sided', False)
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

tex_med = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_MediumWaves_N')
tex_sml = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_SmallWaves_N')

# 100% native world-space animated normal map sample with optional 2D rotation (DotProduct)
def make_wave_layer(y_off, tex, scale_cm, speed_x, speed_y, rot_deg=0.0):
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1400, y_off)
    cm = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1200, y_off)
    cm.set_editor_property('r', True); cm.set_editor_property('g', True); cm.set_editor_property('b', False)
    mel.connect_material_expressions(wp, '', cm, '')

    sc = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1200, y_off + 90)
    sc.set_editor_property('r', 1.0 / scale_cm)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -1000, y_off)
    mel.connect_material_expressions(cm, '', mul, 'A')
    mel.connect_material_expressions(sc, '', mul, 'B')

    uv_src = mul
    if abs(rot_deg) > 1e-3:
        rad = math.radians(rot_deg)
        c, s = math.cos(rad), math.sin(rad)
        v1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -1000, y_off + 120)
        v1.set_editor_property('r', c); v1.set_editor_property('g', -s)
        v2 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -1000, y_off + 200)
        v2.set_editor_property('r', s); v2.set_editor_property('g', c)
        d1 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, -840, y_off)
        mel.connect_material_expressions(mul, '', d1, 'A'); mel.connect_material_expressions(v1, '', d1, 'B')
        d2 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, -840, y_off + 100)
        mel.connect_material_expressions(mul, '', d2, 'A'); mel.connect_material_expressions(v2, '', d2, 'B')
        app = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, -720, y_off)
        mel.connect_material_expressions(d1, '', app, 'A'); mel.connect_material_expressions(d2, '', app, 'B')
        uv_src = app

    pan = mel.create_material_expression(m, unreal.MaterialExpressionPanner, -580, y_off)
    pan.set_editor_property('speed_x', speed_x)
    pan.set_editor_property('speed_y', speed_y)
    mel.connect_material_expressions(uv_src, '', pan, 'Coordinate')

    ts = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -380, y_off)
    ts.set_editor_property('texture', tex)
    ts.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(pan, '', ts, 'UVs')
    return ts

# 3 non-periodic animated wave layers (irrational scales + 37° & 61° rotations -> ZERO tiling!)
w1 = make_wave_layer(900,  tex_med, 190.0,  0.032,  0.018,  0.0)
w2 = make_wave_layer(1250, tex_med, 337.0, -0.022,  0.029, 37.0)
w3 = make_wave_layer(1600, tex_sml,  79.0,  0.048, -0.034, 61.0)

def mask_rg(expr, x, y):
    c = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, x, y)
    c.set_editor_property('r', True); c.set_editor_property('g', True); c.set_editor_property('b', False)
    mel.connect_material_expressions(expr, '', c, '')
    return c

rg1 = mask_rg(w1, -180, 900)
rg2 = mask_rg(w2, -180, 1250)
rg3 = mask_rg(w3, -180, 1600)

c085 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -180, 1340)
c085.set_editor_property('r', 0.85)
m2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -20, 1250)
mel.connect_material_expressions(rg2, '', m2, 'A'); mel.connect_material_expressions(c085, '', m2, 'B')

c055 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -180, 1690)
c055.set_editor_property('r', 0.55)
m3 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -20, 1600)
mel.connect_material_expressions(rg3, '', m3, 'A'); mel.connect_material_expressions(c055, '', m3, 'B')

add12 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 140, 1080)
mel.connect_material_expressions(rg1, '', add12, 'A'); mel.connect_material_expressions(m2, '', add12, 'B')

add123 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 280, 1250)
mel.connect_material_expressions(add12, '', add123, 'A'); mel.connect_material_expressions(m3, '', add123, 'B')

p_nstr = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 280, 1390)
p_nstr.set_editor_property('parameter_name', 'NormalStrength')
p_nstr.set_editor_property('default_value', 1.45)

mul_ns = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 440, 1250)
mel.connect_material_expressions(add123, '', mul_ns, 'A'); mel.connect_material_expressions(p_nstr, '', mul_ns, 'B')

c_z1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 440, 1390)
c_z1.set_editor_property('r', 1.0)
app_n = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, 600, 1250)
mel.connect_material_expressions(mul_ns, '', app_n, 'A'); mel.connect_material_expressions(c_z1, '', app_n, 'B')

norm_out = mel.create_material_expression(m, unreal.MaterialExpressionNormalize, 760, 1250)
mel.connect_material_expressions(app_n, '', norm_out, 'VectorInput')
mel.connect_material_property(norm_out, '', unreal.MaterialProperty.MP_NORMAL)

spec_c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 760, 1080)
spec_c.set_editor_property('r', 0.85)
mel.connect_material_property(spec_c, '', unreal.MaterialProperty.MP_SPECULAR)

# Opacity = BaseOpacity * DepthFade(ShoreFadeDistance)
p_base_op = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 1750)
p_base_op.set_editor_property('parameter_name', 'BaseOpacity')
p_base_op.set_editor_property('default_value', 0.80)

p_shore = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 1850)
p_shore.set_editor_property('parameter_name', 'ShoreFadeDistance')
p_shore.set_editor_property('default_value', 45.0)

df_op = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 660, 1780)
mel.connect_material_expressions(p_base_op, '', df_op, 'InOpacity')
mel.connect_material_expressions(p_shore, '', df_op, 'FadeDistance')
mel.connect_material_property(df_op, '', unreal.MaterialProperty.MP_OPACITY)

# Refraction = Lerp(1.0, RefractionIOR, DepthFade(RefractionFadeDistance))
p_ior = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 2050)
p_ior.set_editor_property('parameter_name', 'RefractionIOR')
p_ior.set_editor_property('default_value', 1.75)

p_rfd = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 2150)
p_rfd.set_editor_property('parameter_name', 'RefractionFadeDistance')
p_rfd.set_editor_property('default_value', 3.0)

c1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 440, 1970)
c1.set_editor_property('r', 1.0)
df_ref = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 660, 2100)
mel.connect_material_expressions(c1, '', df_ref, 'InOpacity')
mel.connect_material_expressions(p_rfd, '', df_ref, 'FadeDistance')

lerp_ref = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 860, 2050)
mel.connect_material_expressions(c1, '', lerp_ref, 'A')
mel.connect_material_expressions(p_ior, '', lerp_ref, 'B')
mel.connect_material_expressions(df_ref, '', lerp_ref, 'Alpha')
mel.connect_material_property(lerp_ref, '', unreal.MaterialProperty.MP_REFRACTION)

mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

LAKE_MI  = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
RIVER_MI = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
lake_mi  = unreal.load_asset(LAKE_MI)
river_mi = unreal.load_asset(RIVER_MI)
lake_mi.set_editor_property('parent', m)
river_mi.set_editor_property('parent', m)

lake_params = {
    'Reflection Multiply':    0.0,
    'Main Roughness':         0.08,
    'Variant Roughness':      0.10,
    'RefractionIOR':          1.75,
    'NormalStrength':         1.45,
    'RefractionFadeDistance': 3.0,
    'BaseOpacity':            0.80,
    'ShoreFadeDistance':      48.0,
}
river_params = {
    'Reflection Multiply':    0.0,
    'Main Roughness':         0.09,
    'Variant Roughness':      0.11,
    'RefractionIOR':          1.85,
    'NormalStrength':         1.55,
    'RefractionFadeDistance': 3.0,
    'BaseOpacity':            0.82,
    'ShoreFadeDistance':      42.0,
}
for k, v in lake_params.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
for k, v in river_params.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)

mel.update_material_instance(lake_mi)
mel.update_material_instance(river_mi)
eal.save_asset(LAKE_MI, only_if_is_dirty=False)
eal.save_asset(RIVER_MI, only_if_is_dirty=False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

print("FIX8_MAT_SAVED_OK | STATS=", mel.get_statistics(m))
