
import os, math, struct, zlib
import unreal

PKG_DIR = "/Game/SektorC/VFX/Schnee_Realistisch"
SCRIPT_DIR = r"D:\SektorC\Scripts\ge72"

# ------------------------------------------------------------------
# 1. Regenerate 256x256 snowflake PNG with mask in RGB AND Alpha
#    (so sampling R or A is ALWAYS soft & round, zero square corners!)
# ------------------------------------------------------------------
def write_png_rgba(path, w, h, rgba_bytes):
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(rgba_bytes[y*stride:(y+1)*stride])
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

W = H = 256
buf = bytearray(W * H * 4)
cx = (W - 1) * 0.5
cy = (H - 1) * 0.5
for y in range(H):
    for x in range(W):
        dx = (x - cx) / (W * 0.5)
        dy = (y - cy) / (H * 0.5)
        r = math.hypot(dx, dy)
        if r >= 0.92:
            a = 0.0
        else:
            ang = math.atan2(dy, dx)
            # Soft glowing snow core (Gaussian)
            core = math.exp(-r * r * 6.5)
            # Delicate 6-fold snow crystal arms
            star6 = pow(max(0.0, math.cos(ang * 3.0)), 8.0)
            branch = 0.6 + 0.4 * math.cos(r * 20.0)
            crystal = star6 * math.exp(-r * r * 3.2) * branch
            # Soft outer puff
            halo = math.exp(-r * r * 3.6) * 0.30
            # Guaranteed smooth zero falloff before border
            edge = max(0.0, min(1.0, (0.90 - r) / 0.32))
            edge = edge * edge * (3.0 - 2.0 * edge)
            a = min(1.0, (core * 0.90 + crystal * 0.42 + halo) * edge)
        v = int(max(0, min(255, round(a * 255.0))))
        idx = (y * W + x) * 4
        buf[idx] = v
        buf[idx+1] = v
        buf[idx+2] = v
        buf[idx+3] = v

png_path = os.path.join(SCRIPT_DIR, "T_Schneeflocke_Niagara.png")
write_png_rgba(png_path, W, H, buf)

tex_path = f"{PKG_DIR}/T_Schneeflocke_Niagara"
task = unreal.AssetImportTask()
task.filename = png_path
task.destination_path = PKG_DIR
task.destination_name = "T_Schneeflocke_Niagara"
task.replace_existing = True
task.automated = True
task.save = False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
tex = unreal.load_asset(tex_path)
tex.set_editor_property("srgb", False)
tex.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
print("Re-imported snowflake mask texture:", tex)

# ------------------------------------------------------------------
# 2. Rebuild Material M_Schneeflocke_Niagara
#    - Samples T_Schneeflocke_Niagara.R (grayscale mask!) AND procedural UV radial mask
#    - World-Space Modulo Wrap in 3200x3200x1600 box with +450 Z offset
#    - MPC_DayNight.NightFactor day/night brightness
#    - CameraDepthFade + DepthFade
# ------------------------------------------------------------------
mat_path = f"{PKG_DIR}/M_Schneeflocke_Niagara"
mat = unreal.load_asset(mat_path)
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

def add_expr(cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)

# Texture sample (Linear Color since sRGB=False)
n_tex = add_expr(unreal.MaterialExpressionTextureSample, -800, -100)
n_tex.set_editor_property("texture", tex)
n_tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)

n_pcol = add_expr(unreal.MaterialExpressionParticleColor, -800, 180)

mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
n_nf = add_expr(unreal.MaterialExpressionCollectionParameter, -1050, -360)
n_nf.set_editor_property("collection", mpc)
n_nf.set_editor_property("parameter_name", "NightFactor")

# Day: bright crisp snow white; Night: soft atmospheric cool-white
n_day = add_expr(unreal.MaterialExpressionConstant3Vector, -1050, -560)
n_day.set_editor_property("constant", unreal.LinearColor(1.05, 1.07, 1.12, 1.0))
n_night = add_expr(unreal.MaterialExpressionConstant3Vector, -1050, -460)
n_night.set_editor_property("constant", unreal.LinearColor(0.55, 0.62, 0.74, 1.0))

n_lerp_col = add_expr(unreal.MaterialExpressionLinearInterpolate, -750, -460)
mel.connect_material_expressions(n_day, "", n_lerp_col, "A")
mel.connect_material_expressions(n_night, "", n_lerp_col, "B")
mel.connect_material_expressions(n_nf, "", n_lerp_col, "Alpha")

# Emissive = Lerp(Day, Night, NightFactor) * ParticleColor.RGB
n_emissive = add_expr(unreal.MaterialExpressionMultiply, -400, -320)
mel.connect_material_expressions(n_lerp_col, "", n_emissive, "A")
mel.connect_material_expressions(n_pcol, "RGB", n_emissive, "B")
mel.connect_material_property(n_emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

# World-Space Modulo Wrap WPO (3200 x 3200 x 1600 cm, Z offset +450 cm -> covers street to rooftops!)
n_ppos = add_expr(unreal.MaterialExpressionParticlePositionWS, -1150, 480)
n_opos = add_expr(unreal.MaterialExpressionObjectPositionWS, -1150, 640)

n_wpo = add_expr(unreal.MaterialExpressionCustom, -520, 500)
n_wpo.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
n_wpo.set_editor_property("description", "WorldSpaceSnowWrapWPO")
inp_p = unreal.CustomInput(); inp_p.set_editor_property("input_name", "ParticlePos")
inp_o = unreal.CustomInput(); inp_o.set_editor_property("input_name", "ObjPos")
n_wpo.set_editor_property("inputs", [inp_p, inp_o])
n_wpo.set_editor_property("code", (
    "float3 BoxSize = float3(3200.0, 3200.0, 1600.0);\n"
    "float3 L = ParticlePos - ObjPos;\n"
    "float3 L_wrap = (frac((L - ObjPos) / BoxSize + 0.5) - 0.5) * BoxSize;\n"
    "return (L_wrap - L) + float3(0.0, 0.0, 450.0);"
))
mel.connect_material_expressions(n_ppos, "", n_wpo, "ParticlePos")
mel.connect_material_expressions(n_opos, "", n_wpo, "ObjPos")
mel.connect_material_property(n_wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

# Combined Mask: Texture.R * Procedural Soft Radial Mask(UV) * EdgeFade * CameraDepthFade
n_uv = add_expr(unreal.MaterialExpressionTextureCoordinate, -1150, 260)
n_pdepth = add_expr(unreal.MaterialExpressionPixelDepth, -1150, 820)

n_mask = add_expr(unreal.MaterialExpressionCustom, -520, 240)
n_mask.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
n_mask.set_editor_property("description", "SnowflakeSoftMaskAndFades")
i_tex = unreal.CustomInput(); i_tex.set_editor_property("input_name", "TexMask")
i_uv  = unreal.CustomInput(); i_uv.set_editor_property("input_name", "UV")
i_p   = unreal.CustomInput(); i_p.set_editor_property("input_name", "ParticlePos")
i_o   = unreal.CustomInput(); i_o.set_editor_property("input_name", "ObjPos")
i_d   = unreal.CustomInput(); i_d.set_editor_property("input_name", "PixDepth")
i_pa  = unreal.CustomInput(); i_pa.set_editor_property("input_name", "PartAlpha")
n_mask.set_editor_property("inputs", [i_tex, i_uv, i_p, i_o, i_d, i_pa])
n_mask.set_editor_property("code", (
    "float2 d = UV * 2.0 - 1.0;\n"
    "float r = length(d);\n"
    "float radial = smoothstep(0.95, 0.25, r);\n"
    "float flake = TexMask * radial;\n"
    "float3 BoxSize = float3(3200.0, 3200.0, 1600.0);\n"
    "float3 L = ParticlePos - ObjPos;\n"
    "float3 L_wrap = (frac((L - ObjPos) / BoxSize + 0.5) - 0.5) * BoxSize;\n"
    "float2 dXY = abs(L_wrap.xy) / (BoxSize.xy * 0.5);\n"
    "float dZ = abs(L_wrap.z) / (BoxSize.z * 0.5);\n"
    "float m = max(max(dXY.x, dXY.y), dZ);\n"
    "float edgeFade = saturate((1.0 - m) * 5.0);\n"
    "float camFade = saturate((PixDepth - 60.0) / 130.0);\n"
    "return flake * PartAlpha * edgeFade * camFade * 0.92;"
))
mel.connect_material_expressions(n_tex, "R", n_mask, "TexMask")
mel.connect_material_expressions(n_uv, "", n_mask, "UV")
mel.connect_material_expressions(n_ppos, "", n_mask, "ParticlePos")
mel.connect_material_expressions(n_opos, "", n_mask, "ObjPos")
mel.connect_material_expressions(n_pdepth, "", n_mask, "PixDepth")
mel.connect_material_expressions(n_pcol, "A", n_mask, "PartAlpha")

n_dfade = add_expr(unreal.MaterialExpressionDepthFade, -220, 240)
n_dfade.set_editor_property("fade_distance_default", 40.0)
mel.connect_material_expressions(n_mask, "", n_dfade, "InOpacity")
mel.connect_material_property(n_dfade, "", unreal.MaterialProperty.MP_OPACITY)

mel.recompile_material(mat)
print("Recompiled soft crystalline M_Schneeflocke_Niagara!")

# ------------------------------------------------------------------
# 3. Tune NS_Schneefall_Realistisch: finer, softer, denser 3D flakes (~6,200 active!)
# ------------------------------------------------------------------
ns = unreal.load_asset(f"{PKG_DIR}/NS_Schneefall_Realistisch")
em = ns.get_editor_property("emitter_handles")[0].get_editor_property("stateless_emitter")

# Increase spawn rate to 620/s * 10s = ~6,200 active 3D flakes in 32x32x16m volume
si = em.get_editor_property("spawn_infos")[0]
si_txt = si.export_text()
si_txt = si_txt.replace("Min=480.000000,Max=480.000000", "Min=620.000000,Max=620.000000")
si_txt = si_txt.replace("ChannelConstantsAndRanges=(480.000000)", "ChannelConstantsAndRanges=(620.000000)")
si.import_text(si_txt)
em.set_editor_property("spawn_infos", [si])

for m in em.get_editor_property("modules"):
    cname = m.get_class().get_name()
    if cname == "NiagaraStatelessModule_InitializeParticle":
        # Finer, natural snowflake sizes: 2.0 cm (fine background) to 5.8 cm (soft foreground)
        ss = m.get_editor_property("sprite_size_distribution")
        ss_txt = ss.export_text()
        ss_txt = ss_txt.replace("Min=(X=3.200000,Y=3.200000),Max=(X=8.500000,Y=8.500000)", "Min=(X=2.000000,Y=2.000000),Max=(X=5.800000,Y=5.800000)")
        ss_txt = ss_txt.replace("ChannelConstantsAndRanges=(3.200000,8.500000)", "ChannelConstantsAndRanges=(2.000000,5.800000)")
        ss.import_text(ss_txt)
        m.set_editor_property("sprite_size_distribution", ss)
    elif cname == "NiagaraStatelessModule_ShapeLocation":
        bs = m.get_editor_property("box_size")
        bs_txt = bs.export_text()
        bs_txt = bs_txt.replace("Min=(X=3600.000000,Y=3600.000000,Z=1800.000000),Max=(X=3600.000000,Y=3600.000000,Z=1800.000000)", "Min=(X=3200.000000,Y=3200.000000,Z=1600.000000),Max=(X=3200.000000,Y=3200.000000,Z=1600.000000)")
        bs_txt = bs_txt.replace("ChannelConstantsAndRanges=(3600.000000,3600.000000,1800.000000)", "ChannelConstantsAndRanges=(3200.000000,3200.000000,1600.000000)")
        bs.import_text(bs_txt)
        m.set_editor_property("box_size", bs)

for r in em.get_editor_property("renderer_properties"):
    r.set_editor_property("material", mat)

# ------------------------------------------------------------------
# 4. Re-capture Day & Dusk (true blue-hour twilight!) screenshots
# ------------------------------------------------------------------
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
os.makedirs(out_dir, exist_ok=True)

cam1 = unreal.Vector(-3500.0, -14500.0, 1980.0)
tgt1 = unreal.Vector(-6200.0, -16800.0, 1950.0)
if snow_actor:
    snow_actor.set_actor_location(unreal.Vector(-4300.0, -15200.0, 1680.0), False, True)
    nc = snow_actor.niagara_component
    nc.set_asset(ns)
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

# Shot 1: Midday
set_dn_time(12.5)
snap(cam1, tgt1, "01_niagara_schnee_tag.png")

# Shot 2: True Blue-Hour Dusk (probe 15.5..16.2 for NightFactor ~0.65-0.85 so sky is dusk-blue + streetlamps on!)
if dn:
    best_h = 16.0
    for h_try in [15.4, 15.6, 15.8, 16.0, 16.15]:
        set_dn_time(h_try)
        nf = dn.get_editor_property("current_night_factor")
        print(f"  dusk probe hour={h_try}: nf={nf:.3f}")
        if 0.65 <= nf <= 0.90:
            best_h = h_try
            break
    set_dn_time(best_h)
    print(f"Selected dusk hour={best_h}, nf={dn.get_editor_property('current_night_factor'):.3f}")
snap(cam1, tgt1, "02_niagara_schnee_daemmerung.png")

# Restore midday
set_dn_time(orig_time)
cap_actor.destroy_actor()
print("REFINE_AND_CAPTURE_DONE")

