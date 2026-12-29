
import unreal, os, sys, time
sys.path.insert(0, r"D:\SektorC\Scripts")
import importlib, switch_season
importlib.reload(switch_season)

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

MAT_SOMMER = "/Game/SektorC/Materials/Sommer_v1"
MAT_FRUEHLING = "/Game/SektorC/Materials/Fruehling_v1"
TEX_DEST = "/Game/SektorC/Textures/Sommer_v1"

# 1. Inspect MI_Leaf_Laub_Fruehling & M_Landscape_Sommer_v1
m_leaf_f = eal.load_asset("/Game/SektorC/Materials/Foliage/MI_Leaf_Laub_Fruehling")
if m_leaf_f:
    print("MI_Leaf_Laub_Fruehling parent:", m_leaf_f.parent.get_path_name() if m_leaf_f.parent else None)
    print("  scalars:", [(str(s.parameter_info.name), round(s.parameter_value,3)) for s in m_leaf_f.scalar_parameter_values])

# 2. Cleanly ensure M_Landscape_Sommer_v1 uses TextureObjectParameter -> TextureSample (zero duplicate param names) & used_with_static_lighting=False
m_land = eal.load_asset(f"{MAT_SOMMER}/M_Landscape_Sommer_v1")
mel.delete_all_material_expressions(m_land)
m_land.set_editor_property("used_with_static_lighting", False)

def add_n(cls, x, y):
    return mel.create_material_expression(m_land, cls, x, y)

wp = add_n(unreal.MaterialExpressionWorldPosition, -1400, -100)
mask_xy = add_n(unreal.MaterialExpressionComponentMask, -1200, -100)
mask_xy.set_editor_property("r", True)
mask_xy.set_editor_property("g", True)
mask_xy.set_editor_property("b", False)
mask_xy.set_editor_property("a", False)
mel.connect_material_expressions(wp, "", mask_xy, "")

p_det = add_n(unreal.MaterialExpressionScalarParameter, -1200, 60)
p_det.set_editor_property("parameter_name", "DetailScaleCm")
p_det.set_editor_property("default_value", 280.0)

p_mac = add_n(unreal.MaterialExpressionScalarParameter, -1200, 160)
p_mac.set_editor_property("parameter_name", "MacroScaleCm")
p_mac.set_editor_property("default_value", 1450.0)

p_tint = add_n(unreal.MaterialExpressionVectorParameter, -760, -340)
p_tint.set_editor_property("parameter_name", "Tint")
p_tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))

p_rmul = add_n(unreal.MaterialExpressionScalarParameter, -760, 540)
p_rmul.set_editor_property("parameter_name", "RoughnessMul")
p_rmul.set_editor_property("default_value", 1.0)

uv_det = add_n(unreal.MaterialExpressionDivide, -980, -100)
mel.connect_material_expressions(mask_xy, "", uv_det, "A")
mel.connect_material_expressions(p_det, "", uv_det, "B")

uv_mac = add_n(unreal.MaterialExpressionDivide, -980, 100)
mel.connect_material_expressions(mask_xy, "", uv_mac, "A")
mel.connect_material_expressions(p_mac, "", uv_mac, "B")

t_d = eal.load_asset(f"{TEX_DEST}/T_Wiese_Sommer_D")
t_n = eal.load_asset(f"{TEX_DEST}/T_Wiese_Sommer_N")
t_r = eal.load_asset(f"{TEX_DEST}/T_Wiese_Sommer_R")

to_d = add_n(unreal.MaterialExpressionTextureObjectParameter, -980, -280)
to_d.set_editor_property("parameter_name", "DiffuseTex")
to_d.set_editor_property("texture", t_d)

s_d1 = add_n(unreal.MaterialExpressionTextureSample, -720, -180)
mel.connect_material_expressions(to_d, "", s_d1, "Tex")
mel.connect_material_expressions(uv_det, "", s_d1, "UVs")

s_d2 = add_n(unreal.MaterialExpressionTextureSample, -720, 40)
mel.connect_material_expressions(to_d, "", s_d2, "Tex")
mel.connect_material_expressions(uv_mac, "", s_d2, "UVs")

lerp_d = add_n(unreal.MaterialExpressionLinearInterpolate, -480, -100)
lerp_d.set_editor_property("const_alpha", 0.38)
mel.connect_material_expressions(s_d1, "", lerp_d, "A")
mel.connect_material_expressions(s_d2, "", lerp_d, "B")

mul_bc = add_n(unreal.MaterialExpressionMultiply, -280, -140)
mel.connect_material_expressions(lerp_d, "", mul_bc, "A")
mel.connect_material_expressions(p_tint, "", mul_bc, "B")

s_n1 = add_n(unreal.MaterialExpressionTextureSampleParameter2D, -720, 260)
s_n1.set_editor_property("parameter_name", "NormalTex")
s_n1.set_editor_property("texture", t_n)
s_n1.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
mel.connect_material_expressions(uv_det, "", s_n1, "UVs")

s_r1 = add_n(unreal.MaterialExpressionTextureSampleParameter2D, -720, 460)
s_r1.set_editor_property("parameter_name", "RoughnessTex")
s_r1.set_editor_property("texture", t_r)
s_r1.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
mel.connect_material_expressions(uv_det, "", s_r1, "UVs")

mul_r = add_n(unreal.MaterialExpressionMultiply, -440, 480)
mel.connect_material_expressions(s_r1, "R", mul_r, "A")
mel.connect_material_expressions(p_rmul, "", mul_r, "B")

mel.connect_material_property(mul_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(s_n1, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(mul_r, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(m_land)
eal.save_loaded_asset(m_land, False)

mi_ls = eal.load_asset(f"{MAT_SOMMER}/MI_Landscape_Sommer_v1")
mel.set_material_instance_texture_parameter_value(mi_ls, "DiffuseTex", t_d)
mel.set_material_instance_texture_parameter_value(mi_ls, "NormalTex", t_n)
mel.set_material_instance_texture_parameter_value(mi_ls, "RoughnessTex", t_r)
mel.set_material_instance_vector_parameter_value(mi_ls, "Tint", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
mel.update_material_instance(mi_ls)
eal.save_loaded_asset(mi_ls, False)

mi_lf = eal.load_asset(f"{MAT_FRUEHLING}/MI_Landscape_Fruehling_v1")
mel.set_material_instance_texture_parameter_value(mi_lf, "DiffuseTex", eal.load_asset(f"{TEX_DEST}/T_Wiese_Fruehling_D"))
mel.set_material_instance_texture_parameter_value(mi_lf, "NormalTex", eal.load_asset(f"{TEX_DEST}/T_Wiese_Fruehling_N"))
mel.set_material_instance_texture_parameter_value(mi_lf, "RoughnessTex", eal.load_asset(f"{TEX_DEST}/T_Wiese_Fruehling_R"))
mel.set_material_instance_vector_parameter_value(mi_lf, "Tint", unreal.LinearColor(1.05, 1.08, 0.98, 1.0))
mel.update_material_instance(mi_lf)
eal.save_loaded_asset(mi_lf, False)

# Clear override_material on all LandscapeComponents (must be None so Landscape builds its own Landscape MICs!)
ls_actor = None
for a in act_sub.get_all_level_actors():
    if a.get_actor_label() == "SC_Landscape_Schlossberg":
        ls_actor = a
        for lc in a.get_components_by_class(unreal.LandscapeComponent):
            lc.set_editor_property("override_material", None)
        break

def set_landscape(mi):
    if ls_actor:
        ls_actor.modify()
        ls_actor.set_editor_property("landscape_material", mi)
        # Re-register landscape actor so all 256 LandscapeComponents rebuild their MICs immediately!
        pass

shot_dir = r"D:\SektorC\Screenshots\ge80"
os.makedirs(shot_dir, exist_ok=True)

def capture_shot(filename, cam_loc, look_at, fov=70.0):
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = act_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc)
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, look_at)
    cap.set_actor_rotation(rot, False)
    comp = cap.capture_component2d
    comp.texture_target = rt
    comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    comp.fov_angle = fov
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, shot_dir, filename)
    act_sub.destroy_actor(cap)
    p_no_ext = os.path.join(shot_dir, filename)
    p_png = p_no_ext if filename.endswith(".png") else p_no_ext + ".png"
    if os.path.exists(p_no_ext) and not filename.endswith(".png"):
        os.replace(p_no_ext, p_png)
    print(f"Captured {p_png} ({os.path.getsize(p_png)//1024 if os.path.exists(p_png) else 0} KB)")

mc = unreal.Vector(-27245, 25177, 1480)
mt = unreal.Vector(-26795, 24727, 1504)
sc = unreal.Vector(-8000, -18000, 1647)
st = unreal.Vector(-6200, -17400, 1647)
lulatsch_loc = unreal.Vector(79835, -159383, 31941)

# 1) FRUEHLING
switch_season.apply_season("fruehling", save=False)
set_landscape(mi_lf)
time.sleep(3.0)
capture_shot("04_fruehling_preview.png",
             unreal.Vector(mc.x, mc.y, mc.z + 115.0),
             unreal.Vector(mt.x + 250.0, mt.y - 250.0, mt.z + 35.0), fov=68.0)

# 2) SOMMER + SAVE
switch_season.apply_season("sommer", save=False)
set_landscape(mi_ls)
time.sleep(3.0)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"FINAL SAVED: dirty_content={len(dc)}, dirty_maps={len(dm)}")

capture_shot("01_sommer_gras_nah.png",
             unreal.Vector(mc.x, mc.y, mc.z + 95.0),
             unreal.Vector(mt.x + 180.0, mt.y - 180.0, mt.z + 25.0), fov=65.0)
capture_shot("02_sommer_strasse_haeuser.png",
             unreal.Vector(sc.x, sc.y, sc.z + 240.0),
             unreal.Vector(st.x, st.y, st.z + 180.0), fov=75.0)
capture_shot("03_sommer_panorama_lulatsch.png",
             unreal.Vector(-12000.0, 12000.0, 7300.0),
             unreal.Vector(lulatsch_loc.x, lulatsch_loc.y, lulatsch_loc.z - 2500.0), fov=72.0)
print("LANDSCAPE_FIX_DONE")
