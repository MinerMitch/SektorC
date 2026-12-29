
import os, time
import unreal

PKG_DIR = "/Game/SektorC/VFX/Schnee_Realistisch"
SCRIPT_DIR = r"D:\SektorC\Scripts\ge72"
png_path = os.path.join(SCRIPT_DIR, "T_Schneeflocke_Niagara.png")

# ------------------------------------------------------------------
# 1. Load or import Texture2D
# ------------------------------------------------------------------
tex_path = f"{PKG_DIR}/T_Schneeflocke_Niagara"
tex = unreal.load_asset(tex_path)
if not tex:
    task = unreal.AssetImportTask()
    task.filename = png_path
    task.destination_path = PKG_DIR
    task.destination_name = "T_Schneeflocke_Niagara"
    task.replace_existing = True
    task.automated = True
    task.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = unreal.load_asset(tex_path)

tex.set_editor_property("srgb", True)
tex.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
print("Texture2D ready:", tex)

# ------------------------------------------------------------------
# 2. Build Material M_Schneeflocke_Niagara
# ------------------------------------------------------------------
mat_path = f"{PKG_DIR}/M_Schneeflocke_Niagara"
if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
    unreal.EditorAssetLibrary.delete_asset(mat_path)

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
mat = asset_tools.create_asset("M_Schneeflocke_Niagara", PKG_DIR, unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property("used_with_niagara_sprites", True)
mat.set_editor_property("two_sided", False)
try:
    mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
except Exception:
    pass

mel = unreal.MaterialEditingLibrary
def add_expr(cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)

n_tex = add_expr(unreal.MaterialExpressionTextureSample, -700, -100)
n_tex.set_editor_property("texture", tex)

n_pcol = add_expr(unreal.MaterialExpressionParticleColor, -700, 180)

mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
n_nf = add_expr(unreal.MaterialExpressionCollectionParameter, -950, -360)
n_nf.set_editor_property("collection", mpc)
n_nf.set_editor_property("parameter_name", "NightFactor")

n_day = add_expr(unreal.MaterialExpressionConstant3Vector, -950, -560)
n_day.set_editor_property("constant", unreal.LinearColor(1.02, 1.04, 1.08, 1.0))
n_night = add_expr(unreal.MaterialExpressionConstant3Vector, -950, -460)
n_night.set_editor_property("constant", unreal.LinearColor(0.46, 0.54, 0.68, 1.0))

n_lerp_col = add_expr(unreal.MaterialExpressionLinearInterpolate, -650, -460)
mel.connect_material_expressions(n_day, "", n_lerp_col, "A")
mel.connect_material_expressions(n_night, "", n_lerp_col, "B")
mel.connect_material_expressions(n_nf, "", n_lerp_col, "Alpha")

n_mul_c1 = add_expr(unreal.MaterialExpressionMultiply, -400, -300)
mel.connect_material_expressions(n_lerp_col, "", n_mul_c1, "A")
mel.connect_material_expressions(n_pcol, "RGB", n_mul_c1, "B")

n_mul_c2 = add_expr(unreal.MaterialExpressionMultiply, -200, -250)
mel.connect_material_expressions(n_mul_c1, "", n_mul_c2, "A")
mel.connect_material_expressions(n_tex, "RGB", n_mul_c2, "B")
mel.connect_material_property(n_mul_c2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

# True World-Space Modulo Wrap + Edge Fade via Custom HLSL
n_ppos = add_expr(unreal.MaterialExpressionParticlePositionWS, -1100, 520)
n_opos = add_expr(unreal.MaterialExpressionObjectPositionWS, -1100, 680)

n_wpo = add_expr(unreal.MaterialExpressionCustom, -500, 540)
n_wpo.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
n_wpo.set_editor_property("description", "WorldSpaceSnowWrapWPO")
inp_p = unreal.CustomInput()
inp_p.set_editor_property("input_name", "ParticlePos")
inp_o = unreal.CustomInput()
inp_o.set_editor_property("input_name", "ObjPos")
n_wpo.set_editor_property("inputs", [inp_p, inp_o])
n_wpo.set_editor_property("code", (
    "float3 BoxSize = float3(3600.0, 3600.0, 1800.0);\n"
    "float3 L = ParticlePos - ObjPos;\n"
    "float3 L_wrap = (frac((L - ObjPos) / BoxSize + 0.5) - 0.5) * BoxSize;\n"
    "return (L_wrap - L) + float3(0.0, 0.0, 700.0);"
))
mel.connect_material_expressions(n_ppos, "", n_wpo, "ParticlePos")
mel.connect_material_expressions(n_opos, "", n_wpo, "ObjPos")
mel.connect_material_property(n_wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

n_edge = add_expr(unreal.MaterialExpressionCustom, -500, 760)
n_edge.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
n_edge.set_editor_property("description", "WorldSpaceSnowEdgeFade")
inp_p2 = unreal.CustomInput()
inp_p2.set_editor_property("input_name", "ParticlePos")
inp_o2 = unreal.CustomInput()
inp_o2.set_editor_property("input_name", "ObjPos")
inp_d2 = unreal.CustomInput()
inp_d2.set_editor_property("input_name", "PixDepth")
n_edge.set_editor_property("inputs", [inp_p2, inp_o2, inp_d2])
n_edge.set_editor_property("code", (
    "float3 BoxSize = float3(3600.0, 3600.0, 1800.0);\n"
    "float3 L = ParticlePos - ObjPos;\n"
    "float3 L_wrap = (frac((L - ObjPos) / BoxSize + 0.5) - 0.5) * BoxSize;\n"
    "float2 dXY = abs(L_wrap.xy) / (BoxSize.xy * 0.5);\n"
    "float dZ = abs(L_wrap.z) / (BoxSize.z * 0.5);\n"
    "float m = max(max(dXY.x, dXY.y), dZ);\n"
    "float edgeFade = saturate((1.0 - m) * 5.0);\n"
    "float camFade = saturate((PixDepth - 55.0) / 120.0);\n"
    "return edgeFade * camFade;"
))
n_pdepth = add_expr(unreal.MaterialExpressionPixelDepth, -1100, 820)
mel.connect_material_expressions(n_ppos, "", n_edge, "ParticlePos")
mel.connect_material_expressions(n_opos, "", n_edge, "ObjPos")
mel.connect_material_expressions(n_pdepth, "", n_edge, "PixDepth")

n_dfade = add_expr(unreal.MaterialExpressionDepthFade, -480, 260)
n_dfade.set_editor_property("fade_distance_default", 45.0)

n_op1 = add_expr(unreal.MaterialExpressionMultiply, -480, 60)
mel.connect_material_expressions(n_tex, "A", n_op1, "A")
mel.connect_material_expressions(n_pcol, "A", n_op1, "B")

n_op_scale = add_expr(unreal.MaterialExpressionConstant, -650, 260)
n_op_scale.set_editor_property("r", 0.90)
n_op2 = add_expr(unreal.MaterialExpressionMultiply, -340, 100)
mel.connect_material_expressions(n_op1, "", n_op2, "A")
mel.connect_material_expressions(n_op_scale, "", n_op2, "B")

n_op4 = add_expr(unreal.MaterialExpressionMultiply, -200, 220)
mel.connect_material_expressions(n_op2, "", n_op4, "A")
mel.connect_material_expressions(n_edge, "", n_op4, "B")

mel.connect_material_expressions(n_op4, "", n_dfade, "InOpacity")
mel.connect_material_property(n_dfade, "", unreal.MaterialProperty.MP_OPACITY)

mel.recompile_material(mat)
print("Compiled Material:", mat_path)

# ------------------------------------------------------------------
# 3. Build Niagara System NS_Schneefall_Realistisch
# ------------------------------------------------------------------
ns_path = f"{PKG_DIR}/NS_Schneefall_Realistisch"
if unreal.EditorAssetLibrary.does_asset_exist(ns_path):
    unreal.EditorAssetLibrary.delete_asset(ns_path)

ns = unreal.EditorAssetLibrary.duplicate_asset("/Niagara/DefaultAssets/Templates/Systems/FountainLightweight", ns_path)
print("Duplicated NiagaraSystem:", ns)

big_bounds = unreal.Box(unreal.Vector(-2400.0, -2400.0, -1400.0), unreal.Vector(2400.0, 2400.0, 2400.0))
big_bounds.is_valid = True
ns.set_editor_property("fixed_bounds", big_bounds)
try:
    ns.set_editor_property("b_fixed_bounds", True)
except Exception:
    pass
ns.set_editor_property("warmup_time", 8.0)
ns.set_editor_property("warmup_tick_count", 16)
ns.set_editor_property("warmup_tick_delta", 0.5)
ns.set_editor_property("cast_shadow", False)

handles = ns.get_editor_property("emitter_handles")
h0 = handles[0]
em = h0.get_editor_property("stateless_emitter")
em.set_editor_property("fixed_bounds", big_bounds)

# SpawnInfo: 480 flakes/sec * ~10s lifetime = ~4,800 active 3D snowflakes!
spawn_infos = em.get_editor_property("spawn_infos")
si = spawn_infos[0]
si_txt = si.export_text()
si_txt = si_txt.replace("Min=90.000000,Max=90.000000", "Min=480.000000,Max=480.000000")
si_txt = si_txt.replace("ChannelConstantsAndRanges=(90.000000)", "ChannelConstantsAndRanges=(480.000000)")
si.import_text(si_txt)
em.set_editor_property("spawn_infos", [si])

# EmitterState: Infinite loop, 10s loop duration
es = em.get_editor_property("emitter_state")
es_txt = es.export_text()
es_txt = es_txt.replace("Min=2.000000,Max=2.000000", "Min=10.000000,Max=10.000000")
es_txt = es_txt.replace("ChannelConstantsAndRanges=(2.000000)", "ChannelConstantsAndRanges=(10.000000)")
es.import_text(es_txt)
em.set_editor_property("emitter_state", es)

for m in em.get_editor_property("modules"):
    cname = m.get_class().get_name()

    if cname == "NiagaraStatelessModule_InitializeParticle":
        m.set_editor_property("module_enabled", True)
        lt = m.get_editor_property("lifetime_distribution")
        lt_txt = lt.export_text()
        lt_txt = lt_txt.replace("Min=1.400000,Max=1.750000", "Min=8.500000,Max=12.500000")
        lt_txt = lt_txt.replace("ChannelConstantsAndRanges=(1.400000,1.750000)", "ChannelConstantsAndRanges=(8.500000,12.500000)")
        lt.import_text(lt_txt)
        m.set_editor_property("lifetime_distribution", lt)

        ss = m.get_editor_property("sprite_size_distribution")
        ss_txt = ss.export_text()
        ss_txt = ss_txt.replace("Min=(X=6.000000,Y=6.000000),Max=(X=12.000000,Y=12.000000)", "Min=(X=3.200000,Y=3.200000),Max=(X=8.500000,Y=8.500000)")
        ss_txt = ss_txt.replace("ChannelConstantsAndRanges=(6.000000,12.000000)", "ChannelConstantsAndRanges=(3.200000,8.500000)")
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
        lv_txt = lv_txt.replace("Mode=NonUniformConstant", "Mode=NonUniformRange")
        lv_txt = lv_txt.replace("Min=(X=0.000000,Y=0.000000,Z=100.000000),Max=(X=0.000000,Y=0.000000,Z=100.000000)", "Min=(X=-15.000000,Y=-20.000000,Z=-155.000000),Max=(X=55.000000,Y=30.000000,Z=-95.000000)")
        lv_txt = lv_txt.replace("ChannelConstantsAndRanges=(0.000000,0.000000,100.000000)", "ChannelConstantsAndRanges=(-15.000000,-20.000000,-155.000000,55.000000,30.000000,-95.000000)")
        lv.import_text(lv_txt)
        m.set_editor_property("linear_velocity_distribution", lv)

    elif cname == "NiagaraStatelessModule_GravityForce":
        m.set_editor_property("module_enabled", False)

    elif cname == "NiagaraStatelessModule_Drag":
        m.set_editor_property("module_enabled", False)

    elif cname == "NiagaraStatelessModule_CurlNoiseForce":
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
        sc = m.get_editor_property("scale_distribution")
        sc_txt = sc.export_text()
        old_vals = "Values=((R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=0.965706),(R=1.000000,G=1.000000,B=1.000000,A=0.873800),(R=1.000000,G=1.000000,B=1.000000,A=0.740741),(R=1.000000,G=1.000000,B=1.000000,A=0.582990),(R=1.000000,G=1.000000,B=1.000000,A=0.417010),(R=1.000000,G=1.000000,B=1.000000,A=0.259259),(R=1.000000,G=1.000000,B=1.000000,A=0.126200),(R=1.000000,G=1.000000,B=1.000000,A=0.034293),(R=1.000000,G=1.000000,B=1.000000,A=0.000000))"
        new_vals = "Values=((R=1.000000,G=1.000000,B=1.000000,A=0.000000),(R=1.000000,G=1.000000,B=1.000000,A=0.750000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=1.000000),(R=1.000000,G=1.000000,B=1.000000,A=0.880000),(R=1.000000,G=1.000000,B=1.000000,A=0.450000),(R=1.000000,G=1.000000,B=1.000000,A=0.000000))"
        if old_vals in sc_txt:
            sc_txt = sc_txt.replace(old_vals, new_vals)
            sc.import_text(sc_txt)
            m.set_editor_property("scale_distribution", sc)
            print("Updated ScaleColor alpha curve cleanly!")

for r in em.get_editor_property("renderer_properties"):
    r.set_editor_property("material", mat)
    print("Assigned material to renderer:", r.get_editor_property("material"))

# ------------------------------------------------------------------
# 4. Place SC_Niagara_Schneefall_Realistisch in L_Schlossberg
#    and set old ring-mesh snowfall actors to standby hidden
# ------------------------------------------------------------------
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

old_ring_names = {
    "SC_Schneefall_Winter_Salzstrasse37",
    "SC_Schneefall_Winter_Schlossschule",
    "SC_Schneefall_Winter_Schlossberg",
    "SC_Schneefall_Winter_Promenade",
}

spawn_loc = unreal.Vector(-3500.0, -14500.0, 1680.0)
existing_niagara = None

for a in actors:
    lbl = a.get_actor_label()
    if lbl in old_ring_names:
        # Remove SC_PlayerSnowfall tag, mark Standby, hide in game & editor (do NOT delete!)
        tags = [t for t in a.tags if str(t) != "SC_PlayerSnowfall"]
        if "SC_Snowfall_Standby" not in [str(t) for t in tags]:
            tags.append(unreal.Name("SC_Snowfall_Standby"))
        a.tags = tags
        a.set_actor_hidden_in_game(True)
        a.set_is_temporarily_hidden_in_editor(True)
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc:
            smc.set_visibility(False, True)
        print(f"Old ring actor set to standby & hidden: {lbl} | tags={[str(t) for t in a.tags]}")
    elif lbl == "SC_Niagara_Schneefall_Realistisch":
        existing_niagara = a

if existing_niagara:
    existing_niagara.destroy_actor()

n_actor = actor_sub.spawn_actor_from_class(unreal.NiagaraActor, spawn_loc, unreal.Rotator(0.0, 0.0, 0.0))
n_actor.set_actor_label("SC_Niagara_Schneefall_Realistisch")
n_actor.tags = [unreal.Name("SC_PlayerSnowfall")]

nc = n_actor.niagara_component
nc.set_asset(ns)
nc.set_editor_property("auto_activate", True)
nc.set_editor_property("cast_shadow", False)
nc.set_editor_property("affect_distance_field_lighting", False)
nc.set_editor_property("affect_dynamic_indirect_lighting", False)
nc.set_editor_property("affect_indirect_lighting_while_hidden", False)
nc.activate(True)
print("Spawned SC_Niagara_Schneefall_Realistisch at:", spawn_loc, "tags:", [str(t) for t in n_actor.tags])
print("ALL_DONE")

