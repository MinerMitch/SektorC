
import os
import unreal

PKG_DIR = "/Game/SektorC/VFX/Schnee_Realistisch"
mat = unreal.load_asset(f"{PKG_DIR}/M_Schneeflocke_Niagara")
ns  = unreal.load_asset(f"{PKG_DIR}/NS_Schneefall_Realistisch")
tex = unreal.load_asset(f"{PKG_DIR}/T_Schneeflocke_Niagara")
mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
mel = unreal.MaterialEditingLibrary

# 1. Polish M_Schneeflocke_Niagara: crisper day/night brightness & fuller box edge fade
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

# Emissive Color with MPC_DayNight.NightFactor
n_nf = add(unreal.MaterialExpressionCollectionParameter, -1100, -380)
n_nf.set_editor_property("collection", mpc)
n_nf.set_editor_property("parameter_name", "NightFactor")

n_day = add(unreal.MaterialExpressionConstant3Vector, -1100, -580)
n_day.set_editor_property("constant", unreal.LinearColor(1.38, 1.40, 1.46, 1.0))

n_night = add(unreal.MaterialExpressionConstant3Vector, -1100, -480)
n_night.set_editor_property("constant", unreal.LinearColor(0.82, 0.88, 1.00, 1.0))

n_lerp = add(unreal.MaterialExpressionLinearInterpolate, -800, -480)
conn(n_day, "", n_lerp, "A")
conn(n_night, "", n_lerp, "B")
conn(n_nf, "", n_lerp, "Alpha")

n_pcol = add(unreal.MaterialExpressionParticleColor, -800, -240)

n_emissive = add(unreal.MaterialExpressionMultiply, -480, -360)
conn(n_lerp, "", n_emissive, "A")
conn(n_pcol, "RGB", n_emissive, "B")
mel.connect_material_property(n_emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

# World-Space Modulo Wrap WPO (3200 x 3200 x 1600 cm, Z offset +450 cm)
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

# Opacity: Tex.R * ParticleColor.A * CameraDepthFade * Fuller BoxEdgeFade -> DepthFade
n_tex = add(unreal.MaterialExpressionTextureSample, -1100, -40)
n_tex.set_editor_property("texture", tex)
n_tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)

# CameraDepthFade = Saturate((PixelDepth - 65) / 135)
n_pd = add(unreal.MaterialExpressionPixelDepth, -1100, 180)
n_c65 = add(unreal.MaterialExpressionConstant, -1100, 260)
n_c65.set_editor_property("r", 65.0)
n_c135 = add(unreal.MaterialExpressionConstant, -920, 280)
n_c135.set_editor_property("r", 135.0)

n_pd_sub = add(unreal.MaterialExpressionSubtract, -920, 180)
conn(n_pd, "", n_pd_sub, "A")
conn(n_c65, "", n_pd_sub, "B")

n_pd_div = add(unreal.MaterialExpressionDivide, -760, 180)
conn(n_pd_sub, "", n_pd_div, "A")
conn(n_c135, "", n_pd_div, "B")

n_camfade = add(unreal.MaterialExpressionSaturate, -600, 180)
conn(n_pd_div, "", n_camfade, "")

# Fuller BoxEdgeFade = Saturate((0.72 - Length(U)) * 4.5)
n_u_len = add(unreal.MaterialExpressionDistance, -420, 340)
n_zero3 = add(unreal.MaterialExpressionConstant3Vector, -600, 360)
n_zero3.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
conn(n_subh, "", n_u_len, "A")
conn(n_zero3, "", n_u_len, "B")

n_c072 = add(unreal.MaterialExpressionConstant, -420, 420)
n_c072.set_editor_property("r", 0.72)

n_e_sub = add(unreal.MaterialExpressionSubtract, -260, 340)
conn(n_c072, "", n_e_sub, "A")
conn(n_u_len, "", n_e_sub, "B")

n_c45 = add(unreal.MaterialExpressionConstant, -260, 420)
n_c45.set_editor_property("r", 4.5)

n_e_mul = add(unreal.MaterialExpressionMultiply, -120, 340)
conn(n_e_sub, "", n_e_mul, "A")
conn(n_c45, "", n_e_mul, "B")

n_edgefade = add(unreal.MaterialExpressionSaturate, 20, 340)
conn(n_e_mul, "", n_edgefade, "")

n_op1 = add(unreal.MaterialExpressionMultiply, -600, -40)
conn(n_tex, "R", n_op1, "A")
conn(n_pcol, "A", n_op1, "B")

n_op2 = add(unreal.MaterialExpressionMultiply, -420, 40)
conn(n_op1, "", n_op2, "A")
conn(n_camfade, "", n_op2, "B")

n_op3 = add(unreal.MaterialExpressionMultiply, -240, 120)
conn(n_op2, "", n_op3, "A")
conn(n_edgefade, "", n_op3, "B")

n_c095 = add(unreal.MaterialExpressionConstant, -240, 220)
n_c095.set_editor_property("r", 0.95)
n_op4 = add(unreal.MaterialExpressionMultiply, -80, 140)
conn(n_op3, "", n_op4, "A")
conn(n_c095, "", n_op4, "B")

n_dfade = add(unreal.MaterialExpressionDepthFade, 80, 140)
n_dfade.set_editor_property("fade_distance_default", 35.0)
conn(n_op4, "", n_dfade, "Opacity")
mel.connect_material_property(n_dfade, "", unreal.MaterialProperty.MP_OPACITY)

mel.recompile_material(mat)
print("Polished M_Schneeflocke_Niagara recompiled!")

# 2. Polish NS_Schneefall_Realistisch: 950 flakes/s (~9,500 active), sprite size 3.0 - 7.8 cm
em = ns.get_editor_property("emitter_handles")[0].get_editor_property("stateless_emitter")
si = em.get_editor_property("spawn_infos")[0]
si_txt = si.export_text()
si_txt = si_txt.replace("Min=620.000000,Max=620.000000", "Min=950.000000,Max=950.000000")
si_txt = si_txt.replace("ChannelConstantsAndRanges=(620.000000)", "ChannelConstantsAndRanges=(950.000000)")
si.import_text(si_txt)
em.set_editor_property("spawn_infos", [si])

for m in em.get_editor_property("modules"):
    if m.get_class().get_name() == "NiagaraStatelessModule_InitializeParticle":
        ss = m.get_editor_property("sprite_size_distribution")
        ss_txt = ss.export_text()
        ss_txt = ss_txt.replace("Min=(X=2.000000,Y=2.000000),Max=(X=5.800000,Y=5.800000)", "Min=(X=3.000000,Y=3.000000),Max=(X=7.800000,Y=7.800000)")
        ss_txt = ss_txt.replace("ChannelConstantsAndRanges=(2.000000,5.800000)", "ChannelConstantsAndRanges=(3.000000,7.800000)")
        ss.import_text(ss_txt)
        m.set_editor_property("sprite_size_distribution", ss)

for r in em.get_editor_property("renderer_properties"):
    r.set_editor_property("material", mat)

# 3. Capture final Day & Dusk screenshots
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

# 4. Save all dirty assets & map L_Schlossberg!
unreal.EditorAssetLibrary.save_directory(PKG_DIR, only_if_is_dirty=False, recursive=True)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
dm = len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
print(f"FINAL_DIRTY: content={dc}, maps={dm}")

