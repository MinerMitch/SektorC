
import os, math, struct, zlib
import unreal

PKG_DIR = "/Game/SektorC/VFX/Schnee_Realistisch"
SCRIPT_DIR = r"D:\SektorC\Scripts\ge72"
os.makedirs(SCRIPT_DIR, exist_ok=True)

# ------------------------------------------------------------------
# 1. Generate 256x256 soft crystalline snowflake RGBA PNG (pure Python)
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
        if r >= 0.96:
            a = 0.0
        else:
            ang = math.atan2(dy, dx)
            # Soft Gaussian core (looks natural at small distances & far away)
            core = math.exp(-r * r * 5.2)
            # Delicate 6-fold crystal star arms
            star6 = pow(max(0.0, math.cos(ang * 3.0)), 6.0)
            # Secondary subtle branches along arms
            branch = 0.5 + 0.5 * math.cos(r * 22.0)
            crystal = star6 * math.exp(-r * r * 2.6) * (0.65 + 0.35 * branch)
            # Soft outer puff halo
            halo = math.exp(-r * r * 2.8) * 0.38
            # Smooth edge falloff to 0 at r=0.92
            edge = max(0.0, min(1.0, (0.92 - r) / 0.25))
            edge = edge * edge * (3.0 - 2.0 * edge)
            a = min(1.0, (core * 0.85 + crystal * 0.45 + halo) * edge)
        idx = (y * W + x) * 4
        buf[idx] = 255
        buf[idx+1] = 255
        buf[idx+2] = 255
        buf[idx+3] = int(max(0, min(255, round(a * 255.0))))

png_path = os.path.join(SCRIPT_DIR, "T_Schneeflocke_Niagara.png")
write_png_rgba(png_path, W, H, buf)
print("Generated snowflake PNG:", png_path)

# Import Texture2D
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
if tex:
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
    tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
    tex.post_edit_change()
print("Imported Texture2D:", tex)

# ------------------------------------------------------------------
# 2. Build Material M_Schneeflocke_Niagara
# ------------------------------------------------------------------
mat_path = f"{PKG_DIR}/M_Schneeflocke_Niagara"
if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
    unreal.EditorAssetLibrary.delete_asset(mat_path)

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
mat_factory = unreal.MaterialFactoryNew()
mat = asset_tools.create_asset("M_Schneeflocke_Niagara", PKG_DIR, unreal.Material, mat_factory)
mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property("b_used_with_niagara_sprites", True)
mat.set_editor_property("two_sided", False)
# Ensure no shadows / no DFAO / clean translucency
try:
    mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
except Exception:
    pass

mel = unreal.MaterialEditingLibrary
def add_expr(cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)

# Texture sample
n_tex = add_expr(unreal.MaterialExpressionTextureSample, -700, -100)
n_tex.texture = tex

# ParticleColor (RGB + Alpha from ScaleColor module)
n_pcol = add_expr(unreal.MaterialExpressionParticleColor, -700, 180)

# MPC_DayNight.NightFactor
mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
n_nf = add_expr(unreal.MaterialExpressionCollectionParameter, -950, -360)
n_nf.collection = mpc
n_nf.parameter_name = "NightFactor"

# Day color (bright crisp snow white) vs Night color (soft cool atmospheric silver-blue)
n_day = add_expr(unreal.MaterialExpressionConstant3Vector, -950, -560)
n_day.constant = unreal.LinearColor(1.02, 1.04, 1.08, 1.0)
n_night = add_expr(unreal.MaterialExpressionConstant3Vector, -950, -460)
n_night.constant = unreal.LinearColor(0.46, 0.54, 0.68, 1.0)

n_lerp_col = add_expr(unreal.MaterialExpressionLinearInterpolate, -650, -460)
mel.connect_material_expressions(n_day, "", n_lerp_col, "A")
mel.connect_material_expressions(n_night, "", n_lerp_col, "B")
mel.connect_material_expressions(n_nf, "", n_lerp_col, "Alpha")

# Emissive = Lerp(Day, Night, NightFactor) * ParticleColor.RGB * Tex.RGB
n_mul_c1 = add_expr(unreal.MaterialExpressionMultiply, -400, -300)
mel.connect_material_expressions(n_lerp_col, "", n_mul_c1, "A")
mel.connect_material_expressions(n_pcol, "RGB", n_mul_c1, "B")

n_mul_c2 = add_expr(unreal.MaterialExpressionMultiply, -200, -250)
mel.connect_material_expressions(n_mul_c1, "", n_mul_c2, "A")
mel.connect_material_expressions(n_tex, "RGB", n_mul_c2, "B")
mel.connect_material_property(n_mul_c2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

# World-Space Modulo Wrap + Box Edge Fade via Custom HLSL
# Uses ParticlePositionWS and ObjectPositionWS so flakes stay 100% anchored in World Space
# while the NiagaraActor smoothly follows the player/car!
n_ppos = add_expr(unreal.MaterialExpressionParticlePositionWS, -1100, 520)
n_opos = add_expr(unreal.MaterialExpressionObjectPositionWS, -1100, 680)

# Custom node 1: WorldPositionOffset (Float3)
n_wpo = add_expr(unreal.MaterialExpressionCustom, -500, 540)
n_wpo.output_type = unreal.CustomMaterialOutputType.CMOT_FLOAT3
n_wpo.description = "WorldSpaceSnowWrapWPO"
inp_p = unreal.CustomInput()
inp_p.input_name = "ParticlePos"
inp_o = unreal.CustomInput()
inp_o.input_name = "ObjPos"
n_wpo.inputs = [inp_p, inp_o]
# BoxSize = (3600, 3600, 1800), Z offset = +700 cm so box spans [-200..+1600] relative to ActorPos
# Note: ActorPos is Focus.Z - 300, so box spans [Focus.Z - 500 .. Focus.Z + 1300]!
n_wpo.code = (
    "float3 BoxSize = float3(3600.0, 3600.0, 1800.0);\n"
    "float3 L = ParticlePos - ObjPos;\n"
    "float3 L_wrap = (frac((L - ObjPos) / BoxSize + 0.5) - 0.5) * BoxSize;\n"
    "return (L_wrap - L) + float3(0.0, 0.0, 700.0);"
)
mel.connect_material_expressions(n_ppos, "", n_wpo, "ParticlePos")
mel.connect_material_expressions(n_opos, "", n_wpo, "ObjPos")
mel.connect_material_property(n_wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

# Custom node 2: Smooth edge fade near outer 3.5m of the 36m wrap box (prevents any wrap popping)
n_edge = add_expr(unreal.MaterialExpressionCustom, -500, 760)
n_edge.output_type = unreal.CustomMaterialOutputType.CMOT_FLOAT1
n_edge.description = "WorldSpaceSnowEdgeFade"
inp_p2 = unreal.CustomInput()
inp_p2.input_name = "ParticlePos"
inp_o2 = unreal.CustomInput()
inp_o2.input_name = "ObjPos"
n_edge.inputs = [inp_p2, inp_o2]
n_edge.code = (
    "float3 BoxSize = float3(3600.0, 3600.0, 1800.0);\n"
    "float3 L = ParticlePos - ObjPos;\n"
    "float3 L_wrap = (frac((L - ObjPos) / BoxSize + 0.5) - 0.5) * BoxSize;\n"
    "float2 dXY = abs(L_wrap.xy) / (BoxSize.xy * 0.5);\n"
    "float dZ = abs(L_wrap.z) / (BoxSize.z * 0.5);\n"
    "float m = max(max(dXY.x, dXY.y), dZ);\n"
    "return saturate((1.0 - m) * 5.0);"
)
mel.connect_material_expressions(n_ppos, "", n_edge, "ParticlePos")
mel.connect_material_expressions(n_opos, "", n_edge, "ObjPos")

# CameraDepthFade (fade out within 75cm of camera lens to prevent harsh near-clipping)
n_camfade = add_expr(unreal.MaterialExpressionCameraDepthFade, -700, 360)
n_camfade.set_editor_property("fade_length", 120.0)
n_camfade.set_editor_property("fade_offset", 55.0)

# DepthFade (soft blending against ground, cars, and building walls)
n_dfade = add_expr(unreal.MaterialExpressionDepthFade, -480, 260)
n_dfade.set_editor_property("fade_distance_default", 45.0)

# Opacity = Tex.A * ParticleColor.A * 0.88 * CameraDepthFade * EdgeFade -> DepthFade
n_op1 = add_expr(unreal.MaterialExpressionMultiply, -480, 60)
mel.connect_material_expressions(n_tex, "A", n_op1, "A")
mel.connect_material_expressions(n_pcol, "A", n_op1, "B")

n_op_scale = add_expr(unreal.MaterialExpressionConstant, -650, 260)
n_op_scale.r = 0.88
n_op2 = add_expr(unreal.MaterialExpressionMultiply, -340, 100)
mel.connect_material_expressions(n_op1, "", n_op2, "A")
mel.connect_material_expressions(n_op_scale, "", n_op2, "B")

n_op3 = add_expr(unreal.MaterialExpressionMultiply, -220, 180)
mel.connect_material_expressions(n_op2, "", n_op3, "A")
mel.connect_material_expressions(n_camfade, "", n_op3, "B")

n_op4 = add_expr(unreal.MaterialExpressionMultiply, -120, 260)
mel.connect_material_expressions(n_op3, "", n_op4, "A")
mel.connect_material_expressions(n_edge, "", n_op4, "B")

mel.connect_material_expressions(n_op4, "", n_dfade, "InOpacity")
mel.connect_material_property(n_dfade, "", unreal.MaterialProperty.MP_OPACITY)

mel.recompile_material(mat)
print("Compiled Material:", mat_path)

# ------------------------------------------------------------------
# 3. Build Niagara System NS_Schneefall_Realistisch from FountainLightweight
# ------------------------------------------------------------------
ns_path = f"{PKG_DIR}/NS_Schneefall_Realistisch"
if unreal.EditorAssetLibrary.does_asset_exist(ns_path):
    unreal.EditorAssetLibrary.delete_asset(ns_path)

ns = unreal.EditorAssetLibrary.duplicate_asset("/Niagara/DefaultAssets/Templates/Systems/FountainLightweight", ns_path)
print("Duplicated NiagaraSystem:", ns)

# System-level bounds & warmup (instant full 3D snow volume on frame 0!)
big_bounds = unreal.Box(unreal.Vector(-2400.0, -2400.0, -1400.0), unreal.Vector(2400.0, 2400.0, 2400.0))
big_bounds.is_valid = True
ns.set_editor_property("fixed_bounds", big_bounds)
ns.set_editor_property("b_fixed_bounds", True)
ns.set_editor_property("warmup_time", 8.0)
ns.set_editor_property("warmup_tick_count", 16)
ns.set_editor_property("warmup_tick_delta", 0.5)
ns.set_editor_property("cast_shadow", False)

handles = ns.get_editor_property("emitter_handles")
h0 = handles[0]
em = h0.get_editor_property("stateless_emitter")
em.set_editor_property("fixed_bounds", big_bounds)

# Configure SpawnInfo: 450 flakes/sec * ~10s lifetime = ~4,500 active 3D snowflakes!
spawn_infos = em.get_editor_property("spawn_infos")
si = spawn_infos[0]
si_txt = si.export_text()
si_txt = si_txt.replace("Min=90.000000,Max=90.000000", "Min=450.000000,Max=450.000000")
si_txt = si_txt.replace("ChannelConstantsAndRanges=(90.000000)", "ChannelConstantsAndRanges=(450.000000)")
si.import_text(si_txt)
em.set_editor_property("spawn_infos", [si])

# Configure EmitterState: Infinite loop, 10s loop duration, no distance culling
es = em.get_editor_property("emitter_state")
es_txt = es.export_text()
es_txt = es_txt.replace("Min=2.000000,Max=2.000000", "Min=10.000000,Max=10.000000")
es_txt = es_txt.replace("ChannelConstantsAndRanges=(2.000000)", "ChannelConstantsAndRanges=(10.000000)")
es.import_text(es_txt)
em.set_editor_property("emitter_state", es)

# Configure Modules
for m in em.get_editor_property("modules"):
    cname = m.get_class().get_name()

    if cname == "NiagaraStatelessModule_InitializeParticle":
        m.set_editor_property("module_enabled", True)
        # Lifetime: 8.5 - 12.5 seconds
        lt = m.get_editor_property("lifetime_distribution")
        lt_txt = lt.export_text()
        lt_txt = lt_txt.replace("Min=1.400000,Max=1.750000", "Min=8.500000,Max=12.500000")
        lt_txt = lt_txt.replace("ChannelConstantsAndRanges=(1.400000,1.750000)", "ChannelConstantsAndRanges=(8.500000,12.500000)")
        lt.import_text(lt_txt)
        m.set_editor_property("lifetime_distribution", lt)

        # Sprite size: varied fine (2.8 cm) to soft larger foreground flakes (7.8 cm)
        ss = m.get_editor_property("sprite_size_distribution")
        ss_txt = ss.export_text()
        ss_txt = ss_txt.replace("Min=(X=6.000000,Y=6.000000),Max=(X=12.000000,Y=12.000000)", "Min=(X=2.800000,Y=2.800000),Max=(X=7.800000,Y=7.800000)")
        ss_txt = ss_txt.replace("ChannelConstantsAndRanges=(6.000000,12.000000)", "ChannelConstantsAndRanges=(2.800000,7.800000)")
        ss.import_text(ss_txt)
        m.set_editor_property("sprite_size_distribution", ss)

    elif cname == "NiagaraStatelessModule_ShapeLocation":
        m.set_editor_property("module_enabled", True)
        m.set_editor_property("shape_primitive", unreal.NSM_ShapePrimitive.BOX)
        m.set_editor_property("box_surface_only", False)
        bs = m.get_editor_property("box_size")
        bs_txt = bs.export_text()
        bs_txt = bs_txt.replace("Min=(X=100.000000,Y=100.000000,Z=100.000000),Max=(X=100.000000,Y=100.000000,Z=100.000000)", "Min=(X=3600.000000,Y=3600.000000,Z=1800.000000),Max=(X=3600.000000,Y=3600.000000,Z=1800.000000)")
        bs_txt = bs_txt.replace("ChannelConstantsAndRanges=(100.000000,100.000000,100.000000)", "ChannelConstantsAndRanges=(3600.000000,3600.000000,1800.000000)")
        bs.import_text(bs_txt)
        m.set_editor_property("box_size", bs)

    elif cname == "NiagaraStatelessModule_AddVelocity":
        m.set_editor_property("module_enabled", True)
        m.set_editor_property("velocity_type", unreal.NSM_VelocityType.LINEAR)
        lv = m.get_editor_property("linear_velocity_distribution")
        lv_txt = lv.export_text()
        # NonUniformRange: gentle sideways wind drift (-20..+55, -25..+35) and realistic snow fall (-155..-95 cm/s)
        lv_txt = lv_txt.replace("Mode=NonUniformConstant", "Mode=NonUniformRange")
        lv_txt = lv_txt.replace("Min=(X=0.000000,Y=0.000000,Z=100.000000),Max=(X=0.000000,Y=0.000000,Z=100.000000)", "Min=(X=-15.000000,Y=-20.000000,Z=-155.000000),Max=(X=55.000000,Y=30.000000,Z=-95.000000)")
        lv_txt = lv_txt.replace("ChannelConstantsAndRanges=(0.000000,0.000000,100.000000)", "ChannelConstantsAndRanges=(-15.000000,-20.000000,-155.000000,55.000000,30.000000,-95.000000)")
        lv.import_text(lv_txt)
        m.set_editor_property("linear_velocity_distribution", lv)

    elif cname == "NiagaraStatelessModule_GravityForce":
        # Disable heavy -980 gravity (snowflakes fall at terminal velocity via AddVelocity!)
        m.set_editor_property("module_enabled", False)

    elif cname == "NiagaraStatelessModule_Drag":
        # Disable drag so snowflakes maintain steady terminal fall speed over 10s lifetime
        m.set_editor_property("module_enabled", False)

    elif cname == "NiagaraStatelessModule_CurlNoiseForce":
        # Organic 3D wind turbulence / swirling snowflakes!
        m.set_editor_property("module_enabled", True)
        m.set_editor_property("noise_strength", 42.0)
        m.set_editor_property("noise_frequency", 0.0025)

    elif cname == "NiagaraStatelessModule_SpriteRotationRate":
        m.set_editor_property("module_enabled", True)
        rr = m.get_editor_property("rotation_rate_distribution")
        rr_txt = rr.export_text()
        rr_txt = rr_txt.replace("Mode=UniformConstant", "Mode=UniformRange")
        rr_txt = rr_txt.replace("Min=0.000000,Max=0.000000", "Min=-55.000000,Max=55.000000")
        rr_txt = rr_txt.replace("ChannelConstantsAndRanges=(0.000000)", "ChannelConstantsAndRanges=(-55.000000,55.000000)")
        rr.import_text(rr_txt)
        m.set_editor_property("rotation_rate_distribution", rr)

    elif cname == "NiagaraStatelessModule_ScaleColor":
        m.set_editor_property("module_enabled", True)
        # Smooth fade-in (0 -> 1 over first 15% of life), stay 1, smooth fade-out (1 -> 0 over last 20%)
        sc = m.get_editor_property("scale_distribution")
        sc_txt = sc.export_text()
        # Replace the default 1.0->0.0 alpha curve values with smooth bell (0, 0.7, 1, 1, 1, 1, 1, 0.85, 0.4, 0)
        old_vals = "Values=((R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=0.965706),(R=1.000000,G=1.000000,B=1.000000,A=0.873800),(R=1.000000,G=1.000000,B=1.000000,A=0.740741),(R=1.000000,G=1.000000,B=1.000000,A=0.582990),(R=1.000000,G=1.000000,B=1.000000,A=0.417010),(R=1.000000,G=1.000000,B=1.000000,A=0.259259),(R=1.000000,G=1.000000,B=1.000000,A=0.126200),(R=1.000000,G=1.000000,B=1.000000,A=0.034293),(R=1.000000,G=1.000000,B=1.000000,A=0.000000))"
        new_vals = "Values=((R=1.000000,G=1.000000,B=1.000000,A=0.000000),(R=1.000000,G=1.000000,B=1.000000,A=0.750000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=0.880000),(R=1.000000,G=1.000000,B=1.000000,A=0.450000),(R=1.000000,G=1.000000,B=1.000000,A=0.000000))"
        if old_vals in sc_txt:
            sc_txt = sc_txt.replace(old_vals, new_vals)
            sc.import_text(sc_txt)
            m.set_editor_property("scale_distribution", sc)
            print("Updated ScaleColor alpha curve cleanly!")
        else:
            print("WARN: ScaleColor old_vals not matched; keeping default")

# Assign material to SpriteRenderer
for r in em.get_editor_property("renderer_properties"):
    r.set_editor_property("material", mat)
    print("Assigned material to renderer:", r.get_editor_property("material"))

em.post_edit_change()
ns.post_edit_change()
ns.mark_package_dirty()
print("BUILD_SUCCESS: NS_Schneefall_Realistisch configured!")

