
import os
import unreal

PKG_DIR = "/Game/SektorC/VFX/Schnee_Realistisch"
tex = unreal.load_asset(f"{PKG_DIR}/T_Schneeflocke_Niagara")
mat = unreal.load_asset(f"{PKG_DIR}/M_Schneeflocke_Niagara")
mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
mel = unreal.MaterialEditingLibrary

mel.delete_all_material_expressions(mat)

mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property("used_with_niagara_sprites", True)
mat.set_editor_property("two_sided", False)
try:
    mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
except Exception:
    pass

def add(cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)

def conn(src, src_pin, dst, dst_pin):
    ok = mel.connect_material_expressions(src, src_pin, dst, dst_pin)
    if not ok:
        print(f"WARN connect failed: {src.get_class().get_name()}.{src_pin} -> {dst.get_class().get_name()}.{dst_pin}")

# ---- 1. Emissive Color: Day/Night lerp via MPC_DayNight.NightFactor * ParticleColor.RGB ----
n_nf = add(unreal.MaterialExpressionCollectionParameter, -1100, -380)
n_nf.set_editor_property("collection", mpc)
n_nf.set_editor_property("parameter_name", "NightFactor")

n_day = add(unreal.MaterialExpressionConstant3Vector, -1100, -580)
n_day.set_editor_property("constant", unreal.LinearColor(1.06, 1.08, 1.12, 1.0))

n_night = add(unreal.MaterialExpressionConstant3Vector, -1100, -480)
n_night.set_editor_property("constant", unreal.LinearColor(0.58, 0.65, 0.78, 1.0))

n_lerp = add(unreal.MaterialExpressionLinearInterpolate, -800, -480)
conn(n_day, "", n_lerp, "A")
conn(n_night, "", n_lerp, "B")
conn(n_nf, "", n_lerp, "Alpha")

n_pcol = add(unreal.MaterialExpressionParticleColor, -800, -240)

n_emissive = add(unreal.MaterialExpressionMultiply, -480, -360)
conn(n_lerp, "", n_emissive, "A")
conn(n_pcol, "RGB", n_emissive, "B")
mel.connect_material_property(n_emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

# ---- 2. True World-Space Modulo Wrap (100% native LWC-safe MaterialExpression nodes!) ----
# Math:
#   L = ParticlePositionWS - ObjectPositionWS       (local falling/swirling offset)
#   W = L - ObjectPositionWS                        (subtract actor movement)
#   U = Frac(W / BoxSize + 0.5) - 0.5               (wrap cleanly into [-0.5, +0.5])
#   L_wrap = U * BoxSize
#   WPO = (L_wrap - L) + (0, 0, 450)
n_ppos = add(unreal.MaterialExpressionParticlePositionWS, -1500, 420)
n_opos = add(unreal.MaterialExpressionObjectPositionWS, -1500, 580)

n_L = add(unreal.MaterialExpressionSubtract, -1260, 440)
conn(n_ppos, "", n_L, "A")
conn(n_opos, "", n_L, "B")

n_W = add(unreal.MaterialExpressionSubtract, -1080, 520)
conn(n_L, "", n_W, "A")
conn(n_opos, "", n_W, "B")

n_box = add(unreal.MaterialExpressionConstant3Vector, -1260, 720)
n_box.set_editor_property("constant", unreal.LinearColor(3200.0, 3200.0, 1600.0, 1.0))

n_div = add(unreal.MaterialExpressionDivide, -900, 560)
conn(n_W, "", n_div, "A")
conn(n_box, "", n_div, "B")

n_half = add(unreal.MaterialExpressionConstant, -1080, 720)
n_half.set_editor_property("r", 0.5)

n_addh = add(unreal.MaterialExpressionAdd, -740, 560)
conn(n_div, "", n_addh, "A")
conn(n_half, "", n_addh, "B")

n_frac = add(unreal.MaterialExpressionFrac, -580, 560)
conn(n_addh, "", n_frac, "")

n_subh = add(unreal.MaterialExpressionSubtract, -420, 560)
conn(n_frac, "", n_subh, "A")
conn(n_half, "", n_subh, "B")

n_Lwrap = add(unreal.MaterialExpressionMultiply, -260, 560)
conn(n_subh, "", n_Lwrap, "A")
conn(n_box, "", n_Lwrap, "B")

n_delta = add(unreal.MaterialExpressionSubtract, -100, 480)
conn(n_Lwrap, "", n_delta, "A")
conn(n_L, "", n_delta, "B")

n_zoff = add(unreal.MaterialExpressionConstant3Vector, -260, 740)
n_zoff.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 450.0, 1.0))

n_wpo = add(unreal.MaterialExpressionAdd, 80, 520)
conn(n_delta, "", n_wpo, "A")
conn(n_zoff, "", n_wpo, "B")
mel.connect_material_property(n_wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

# ---- 3. Opacity: Soft Snowflake Texture.R * ParticleColor.A * CameraDepthFade * BoxEdgeFade -> DepthFade ----
n_tex = add(unreal.MaterialExpressionTextureSample, -1100, -40)
n_tex.set_editor_property("texture", tex)
n_tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)

# CameraDepthFade = Saturate((PixelDepth - 65) / 140)
n_pd = add(unreal.MaterialExpressionPixelDepth, -1100, 180)
n_c65 = add(unreal.MaterialExpressionConstant, -1100, 260)
n_c65.set_editor_property("r", 65.0)
n_c140 = add(unreal.MaterialExpressionConstant, -920, 280)
n_c140.set_editor_property("r", 140.0)

n_pd_sub = add(unreal.MaterialExpressionSubtract, -920, 180)
conn(n_pd, "", n_pd_sub, "A")
conn(n_c65, "", n_pd_sub, "B")

n_pd_div = add(unreal.MaterialExpressionDivide, -760, 180)
conn(n_pd_sub, "", n_pd_div, "A")
conn(n_c140, "", n_pd_div, "B")

n_camfade = add(unreal.MaterialExpressionSaturate, -600, 180)
conn(n_pd_div, "", n_camfade, "")

# BoxEdgeFade: smooth fade near outer 20% of wrap box using |U| (from n_subh in [-0.5, +0.5])
# edge = Saturate((0.5 - Length(U)) * 5.0)
n_u_len = add(unreal.MaterialExpressionVectorNoise if False else unreal.MaterialExpressionDistance, -420, 340)
n_zero3 = add(unreal.MaterialExpressionConstant3Vector, -600, 360)
n_zero3.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
conn(n_subh, "", n_u_len, "A")
conn(n_zero3, "", n_u_len, "B")

n_e_sub = add(unreal.MaterialExpressionSubtract, -260, 340)
conn(n_half, "", n_e_sub, "A")
conn(n_u_len, "", n_e_sub, "B")

n_c5 = add(unreal.MaterialExpressionConstant, -260, 420)
n_c5.set_editor_property("r", 5.0)

n_e_mul = add(unreal.MaterialExpressionMultiply, -120, 340)
conn(n_e_sub, "", n_e_mul, "A")
conn(n_c5, "", n_e_mul, "B")

n_edgefade = add(unreal.MaterialExpressionSaturate, 20, 340)
conn(n_e_mul, "", n_edgefade, "")

# Combine: Tex.R * ParticleColor.A * CameraDepthFade * EdgeFade * 0.90
n_op1 = add(unreal.MaterialExpressionMultiply, -600, -40)
conn(n_tex, "R", n_op1, "A")
conn(n_pcol, "A", n_op1, "B")

n_op2 = add(unreal.MaterialExpressionMultiply, -420, 40)
conn(n_op1, "", n_op2, "A")
conn(n_camfade, "", n_op2, "B")

n_op3 = add(unreal.MaterialExpressionMultiply, -240, 120)
conn(n_op2, "", n_op3, "A")
conn(n_edgefade, "", n_op3, "B")

n_c09 = add(unreal.MaterialExpressionConstant, -240, 220)
n_c09.set_editor_property("r", 0.90)
n_op4 = add(unreal.MaterialExpressionMultiply, -80, 140)
conn(n_op3, "", n_op4, "A")
conn(n_c09, "", n_op4, "B")

# DepthFade (soft blending against ground & walls)
n_dfade = add(unreal.MaterialExpressionDepthFade, 80, 140)
n_dfade.set_editor_property("fade_distance_default", 40.0)
conn(n_op4, "", n_dfade, "Opacity")
mel.connect_material_property(n_dfade, "", unreal.MaterialProperty.MP_OPACITY)

mel.recompile_material(mat)
stats = mel.get_statistics(mat)
print("Material recompiled! Stats:", stats)

# Re-capture Day & Dusk screenshots
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

ppv = dn = snow_actor = None
for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if cls == "PostProcessVolume" and ("Noir" in lbl or a.unbound):
        ppv = a
    elif cls == "SceneCapture2D":
        a.destroy_actor()
    elif "DayNight" in lbl:
        dn = a
    elif lbl == "SC_Niagara_Schneefall_Realistisch":
        snow_actor = a

out_dir = r"D:\SektorC\Screenshots\ge72"
cam1 = unreal.Vector(-3500.0, -14500.0, 1980.0)
tgt1 = unreal.Vector(-6200.0, -16800.0, 1950.0)
if snow_actor:
    snow_actor.set_actor_location(unreal.Vector(-4300.0, -15200.0, 1680.0), False, True)
    nc = snow_actor.niagara_component
    nc.reinitialize_system()
    nc.activate(True)
    nc.advance_simulation_by_time(4.0, 0.05)

rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap_actor = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
cap_comp = cap_actor.capture_component2d
cap_comp.texture_target = rt
cap_comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cap_comp.capture_every_frame = False
cap_comp.capture_on_movement = False
cap_comp.fov_angle = 65.0

if ppv:
    s = ppv.settings
    s.override_dynamic_global_illumination_method = True
    s.dynamic_global_illumination_method = unreal.DynamicGlobalIlluminationMethod.NONE
    s.override_reflection_method = True
    s.reflection_method = unreal.ReflectionMethod.NONE
    cap_comp.post_process_settings = s
    cap_comp.post_process_blend_weight = 1.0

def set_dn_time(h):
    if not dn:
        return
    dn.set_editor_property("time_of_day_hours", float(h))
    try:
        dn.call_method("ApplyLightingForCurrentTime")
    except Exception:
        pass

def snap(cam_loc, target_loc, filename):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target_loc)
    cap_actor.set_actor_location_and_rotation(cam_loc, rot, False, True)
    for _ in range(6):
        cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, filename)
    print("CAPTURED:", os.path.join(out_dir, filename))

orig_time = dn.get_editor_property("time_of_day_hours") if dn else 12.5

set_dn_time(12.5)
snap(cam1, tgt1, "01_niagara_schnee_tag.png")

set_dn_time(15.95)
snap(cam1, tgt1, "02_niagara_schnee_daemmerung.png")

set_dn_time(orig_time)
cap_actor.destroy_actor()
print("FIX_MAT_DONE")

