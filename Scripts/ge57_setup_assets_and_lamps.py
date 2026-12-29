import os
import unreal

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# 1) Create /Game/SektorC/Materials/MPC_DayNight
mpc_path = "/Game/SektorC/Materials/MPC_DayNight"
if eal.does_asset_exist(mpc_path):
    mpc = eal.load_asset(mpc_path)
    print("Loaded existing MPC:", mpc_path)
else:
    mpc_factory = unreal.MaterialParameterCollectionFactoryNew()
    mpc = asset_tools.create_asset("MPC_DayNight", "/Game/SektorC/Materials", unreal.MaterialParameterCollection, mpc_factory)
    print("Created MPC:", mpc.get_path_name())

scalar_night = unreal.CollectionScalarParameter()
scalar_night.set_editor_property("parameter_name", unreal.Name("NightFactor"))
scalar_night.set_editor_property("default_value", 0.0)

scalar_str = unreal.CollectionScalarParameter()
scalar_str.set_editor_property("parameter_name", unreal.Name("LampEmissiveStrength"))
scalar_str.set_editor_property("default_value", 18.0)

vec_col = unreal.CollectionVectorParameter()
vec_col.set_editor_property("parameter_name", unreal.Name("LampEmissiveColor"))
vec_col.set_editor_property("default_value", unreal.LinearColor(1.0, 0.68, 0.28, 1.0))

mpc.set_editor_property("scalar_parameters", [scalar_night, scalar_str])
mpc.set_editor_property("vector_parameters", [vec_col])
eal.save_loaded_asset(mpc, only_if_is_dirty=False)
print("Saved MPC_DayNight with NightFactor, LampEmissiveStrength, LampEmissiveColor")

# 2) Create /Game/SektorC/Materials/M_Strassenlaterne_Leuchte
mat_path = "/Game/SektorC/Materials/M_Strassenlaterne_Leuchte"
if eal.does_asset_exist(mat_path):
    mat = eal.load_asset(mat_path)
    mel.delete_all_material_expressions(mat)
    print("Rebuilding existing Material:", mat_path)
else:
    mat_factory = unreal.MaterialFactoryNew()
    mat = asset_tools.create_asset("M_Strassenlaterne_Leuchte", "/Game/SektorC/Materials", unreal.Material, mat_factory)
    print("Created Material:", mat.get_path_name())

# BaseColor & Roughness
n_base = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -400, -250)
n_base.set_editor_property("parameter_name", unreal.Name("GlassBaseColor"))
n_base.set_editor_property("default_value", unreal.LinearColor(0.92, 0.88, 0.80, 1.0))
mel.connect_material_property(n_base, "", unreal.MaterialProperty.MP_BASE_COLOR)

n_rough = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -400, -50)
n_rough.set_editor_property("parameter_name", unreal.Name("GlassRoughness"))
n_rough.set_editor_property("default_value", 0.18)
mel.connect_material_property(n_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)

# MPC NightFactor
n_night = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -900, 150)
n_night.set_editor_property("collection", mpc)
n_night.set_editor_property("parameter_name", unreal.Name("NightFactor"))

# PerInstanceRandom stagger: saturate((NightFactor - PerInstanceRandom * 0.25) / 0.75)
n_rand = mel.create_material_expression(mat, unreal.MaterialExpressionPerInstanceRandom, -1050, 300)
n_c25 = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -1050, 420)
n_c25.set_editor_property("r", 0.25)
n_rand_scaled = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -850, 320)
mel.connect_material_expressions(n_rand, "", n_rand_scaled, "A")
mel.connect_material_expressions(n_c25, "", n_rand_scaled, "B")

n_sub = mel.create_material_expression(mat, unreal.MaterialExpressionSubtract, -680, 220)
mel.connect_material_expressions(n_night, "", n_sub, "A")
mel.connect_material_expressions(n_rand_scaled, "", n_sub, "B")

n_c75 = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -680, 360)
n_c75.set_editor_property("r", 0.75)
n_div = mel.create_material_expression(mat, unreal.MaterialExpressionDivide, -520, 240)
mel.connect_material_expressions(n_sub, "", n_div, "A")
mel.connect_material_expressions(n_c75, "", n_div, "B")

n_sat = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, -380, 240)
mel.connect_material_expressions(n_div, "", n_sat, "")

# MPC LampEmissiveStrength * LocalEmissiveMultiplier * LampEmissiveColor
n_str = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -600, 480)
n_str.set_editor_property("collection", mpc)
n_str.set_editor_property("parameter_name", unreal.Name("LampEmissiveStrength"))

n_loc_mult = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 620)
n_loc_mult.set_editor_property("parameter_name", unreal.Name("LocalEmissiveMultiplier"))
n_loc_mult.set_editor_property("default_value", 1.0)

n_mul1 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -380, 500)
mel.connect_material_expressions(n_str, "", n_mul1, "A")
mel.connect_material_expressions(n_loc_mult, "", n_mul1, "B")

n_mul2 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -220, 340)
mel.connect_material_expressions(n_sat, "", n_mul2, "A")
mel.connect_material_expressions(n_mul1, "", n_mul2, "B")

n_col = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -400, 720)
n_col.set_editor_property("collection", mpc)
n_col.set_editor_property("parameter_name", unreal.Name("LampEmissiveColor"))

n_emissive = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -80, 420)
mel.connect_material_expressions(n_mul2, "", n_emissive, "A")
mel.connect_material_expressions(n_col, "", n_emissive, "B")

mel.connect_material_property(n_emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

mel.recompile_material(mat)
eal.save_loaded_asset(mat, only_if_is_dirty=False)
print("Compiled & saved M_Strassenlaterne_Leuchte")

# 3) Create MI_Strassenlaterne_Opalglas for Kuechwald park lamps
mi_path = "/Game/SektorC/Materials/MI_Strassenlaterne_Opalglas"
if eal.does_asset_exist(mi_path):
    mi_opal = eal.load_asset(mi_path)
else:
    mi_factory = unreal.MaterialInstanceConstantFactoryNew()
    mi_opal = asset_tools.create_asset("MI_Strassenlaterne_Opalglas", "/Game/SektorC/Materials", unreal.MaterialInstanceConstant, mi_factory)
mi_opal.set_editor_property("parent", mat)
mel.set_material_instance_scalar_parameter_value(mi_opal, "LocalEmissiveMultiplier", 0.78)
mel.set_material_instance_scalar_parameter_value(mi_opal, "GlassRoughness", 0.25)
mel.set_material_instance_vector_parameter_value(mi_opal, "GlassBaseColor", unreal.LinearColor(0.95, 0.93, 0.88, 1.0))
mel.update_material_instance(mi_opal)
eal.save_loaded_asset(mi_opal, only_if_is_dirty=False)
print("Saved MI_Strassenlaterne_Opalglas")

# 4) Override glass slot on the 5 HISM_SM_Strassenlaterne* actors & extract all 285 lamp head positions
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

lamp_rows = []
updated_hisims = 0

for a in actors:
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    for c in comps:
        sm = c.static_mesh
        if not sm:
            continue
        sm_name = sm.get_name().lower()
        if "laterne" not in sm_name and "laterne" not in a.get_actor_label().lower():
            continue

        # Assign emissive material to glass slot (RQ_Leuchte_Licht or RQ_Opalglas)
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            mname = m.get_name().lower() if m else ""
            if "leuchte" in mname or "m_strassenlaterne_leuchte" in mname:
                c.set_material(i, mat)
                updated_hisims += 1
                print(f"  Assigned M_Strassenlaterne_Leuchte to {a.get_actor_label()} slot {i}")
            elif "opalglas" in mname:
                c.set_material(i, mi_opal)
                updated_hisims += 1
                print(f"  Assigned MI_Strassenlaterne_Opalglas to {a.get_actor_label()} slot {i}")

        # Extract exact lamp head world coordinates
        bb = sm.get_bounding_box()
        local_head = unreal.Vector(bb.max.x * 0.88, 0.5 * (bb.min.y + bb.max.y), bb.max.z - 22.0)
        cnt = c.get_instance_count()
        for idx in range(cnt):
            wt = c.get_instance_transform(idx, world_space=True)
            world_head = wt.transform_location(local_head)
            lamp_rows.append((world_head.x, world_head.y, world_head.z, a.get_actor_label()))

csv_dir = r"D:\SektorC\UnrealProject\SektorC\Content\SektorC\Data"
os.makedirs(csv_dir, exist_ok=True)
csv_path = os.path.join(csv_dir, "StreetLampPositions.csv")
with open(csv_path, "w", encoding="utf-8") as f:
    f.write("x,y,z,source_actor\n")
    for x, y, z, src in lamp_rows:
        f.write(f"{x:.2f},{y:.2f},{z:.2f},{src}\n")

print(f"EXTRACTED_LAMPS: {len(lamp_rows)} -> {csv_path}")
print(f"UPDATED_HISM_SLOTS: {updated_hisims}")
