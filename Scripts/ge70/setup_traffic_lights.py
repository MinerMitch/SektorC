import unreal, math, json, os

PACKAGE_DIR = "/Game/SektorC/Materials/Ampeln_Live"
MPC_NAME = "MPC_TrafficLights"
MPC_PATH = f"{PACKAGE_DIR}/{MPC_NAME}"
MASTER_NAME = "M_Ampel_Linse_Live"
MASTER_PATH = f"{PACKAGE_DIR}/{MASTER_NAME}"

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary

def ensure_asset(pkg_path, asset_name, asset_class, factory):
    full_path = f"{pkg_path}/{asset_name}"
    if unreal.EditorAssetLibrary.does_asset_exist(full_path):
        return unreal.EditorAssetLibrary.load_asset(full_path)
    return asset_tools.create_asset(asset_name, pkg_path, asset_class, factory)

# 1. Create / update MPC_TrafficLights
mpc = ensure_asset(PACKAGE_DIR, MPC_NAME, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
scalar_defaults = [
    ("A_Red", 0.0),
    ("A_Yellow", 0.0),
    ("A_Green", 1.0),
    ("B_Red", 1.0),
    ("B_Yellow", 0.0),
    ("B_Green", 0.0),
    ("PedA_Red", 0.0),
    ("PedA_Green", 1.0),
    ("PedB_Red", 1.0),
    ("PedB_Green", 0.0),
    ("EmissiveBoost", 15.0),
]

scalar_params = []
for pname, pval in scalar_defaults:
    p = unreal.CollectionScalarParameter()
    p.set_editor_property("parameter_name", pname)
    p.set_editor_property("default_value", float(pval))
    scalar_params.append(p)

mpc.set_editor_property("scalar_parameters", scalar_params)
mpc.modify()
unreal.EditorAssetLibrary.save_loaded_asset(mpc, False)
print("MPC READY:", mpc.get_path_name(), "params:", len(scalar_params))

# 2. Build Master Material M_Ampel_Linse_Live
mat = ensure_asset(PACKAGE_DIR, MASTER_NAME, unreal.Material, unreal.MaterialFactoryNew())
mel.delete_all_material_expressions(mat)

# Base PBR properties: dark glossy lens when off
off_tint = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -300)
off_tint.set_editor_property("parameter_name", "OffTint")
off_tint.set_editor_property("default_value", unreal.LinearColor(0.03, 0.03, 0.03, 1.0))

signal_color = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -100)
signal_color.set_editor_property("parameter_name", "SignalColor")
signal_color.set_editor_property("default_value", unreal.LinearColor(1.0, 0.05, 0.02, 1.0))

rough_c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, -180)
rough_c.set_editor_property("r", 0.18)

metal_c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, -240)
metal_c.set_editor_property("r", 0.05)

spec_c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, -120)
spec_c.set_editor_property("r", 0.85)

# Combine 10 MPC signal channels weighted by per-instance ScalarParameters W_<Name>
signal_names = [
    "A_Red", "A_Yellow", "A_Green",
    "B_Red", "B_Yellow", "B_Green",
    "PedA_Red", "PedA_Green",
    "PedB_Red", "PedB_Green",
]

sum_node = None
for idx, sname in enumerate(signal_names):
    y = idx * 130
    mpc_node = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -1100, y)
    mpc_node.set_editor_property("collection", mpc)
    mpc_node.set_editor_property("parameter_name", sname)

    w_node = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -1100, y + 60)
    w_node.set_editor_property("parameter_name", f"W_{sname}")
    w_node.set_editor_property("default_value", 0.0)

    mul_node = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -850, y + 20)
    mel.connect_material_expressions(mpc_node, "", mul_node, "A")
    mel.connect_material_expressions(w_node, "", mul_node, "B")

    if sum_node is None:
        sum_node = mul_node
    else:
        add_node = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, -650, y + 20)
        mel.connect_material_expressions(sum_node, "", add_node, "A")
        mel.connect_material_expressions(mul_node, "", add_node, "B")
        sum_node = add_node

# Clamp SignalOn to [0, 1]
sat_node = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, -480, 400)
mel.connect_material_expressions(sum_node, "", sat_node, "")

# BaseColor = Lerp(OffTint, SignalColor * 0.65, SignalOn)
bc_lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -260, -320)
mel.connect_material_expressions(off_tint, "", bc_lerp, "A")
mel.connect_material_expressions(signal_color, "", bc_lerp, "B")
mel.connect_material_expressions(sat_node, "", bc_lerp, "Alpha")

# EmissiveBoost from MPC
boost_node = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -480, 560)
boost_node.set_editor_property("collection", mpc)
boost_node.set_editor_property("parameter_name", "EmissiveBoost")

# Slight hot-center Fresnel (brighter center, softer rim like real traffic lens)
fresnel = mel.create_material_expression(mat, unreal.MaterialExpressionFresnel, -480, 700)
fresnel.set_editor_property("exponent", 2.0)
one_minus = mel.create_material_expression(mat, unreal.MaterialExpressionOneMinus, -320, 700)
mel.connect_material_expressions(fresnel, "", one_minus, "")
lens_curve = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -180, 680)
c_rim = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -320, 620)
c_rim.set_editor_property("r", 0.55)
c_center = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -320, 660)
c_center.set_editor_property("r", 1.25)
mel.connect_material_expressions(c_rim, "", lens_curve, "A")
mel.connect_material_expressions(c_center, "", lens_curve, "B")
mel.connect_material_expressions(one_minus, "", lens_curve, "Alpha")

# Emissive = SignalColor * SignalOn * EmissiveBoost * LensCurve
em_1 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -260, 420)
mel.connect_material_expressions(sat_node, "", em_1, "A")
mel.connect_material_expressions(boost_node, "", em_1, "B")

em_2 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -100, 460)
mel.connect_material_expressions(em_1, "", em_2, "A")
mel.connect_material_expressions(lens_curve, "", em_2, "B")

em_final = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, 60, 380)
mel.connect_material_expressions(signal_color, "", em_final, "A")
mel.connect_material_expressions(em_2, "", em_final, "B")

mel.connect_material_property(bc_lerp, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(metal_c, "", unreal.MaterialProperty.MP_METALLIC)
mel.connect_material_property(spec_c, "", unreal.MaterialProperty.MP_SPECULAR)
mel.connect_material_property(rough_c, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(em_final, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

mel.recompile_material(mat)
unreal.EditorAssetLibrary.save_loaded_asset(mat, False)
print("MASTER MATERIAL READY:", mat.get_path_name())

# 3. Create 10 Material Instances
# Authentic German StVO traffic light colors (sRGB -> Linear approx)
COLOR_RED = unreal.LinearColor(1.0, 0.025, 0.008, 1.0)
COLOR_YELLOW = unreal.LinearColor(1.0, 0.42, 0.0, 1.0)
COLOR_GREEN = unreal.LinearColor(0.0, 0.85, 0.28, 1.0)

OFF_RED = unreal.LinearColor(0.045, 0.008, 0.005, 1.0)
OFF_YELLOW = unreal.LinearColor(0.045, 0.026, 0.004, 1.0)
OFF_GREEN = unreal.LinearColor(0.005, 0.038, 0.015, 1.0)

mi_specs = [
    ("MI_Ampel_A_Rot", "A_Red", COLOR_RED, OFF_RED),
    ("MI_Ampel_A_Gelb", "A_Yellow", COLOR_YELLOW, OFF_YELLOW),
    ("MI_Ampel_A_Gruen", "A_Green", COLOR_GREEN, OFF_GREEN),
    ("MI_Ampel_B_Rot", "B_Red", COLOR_RED, OFF_RED),
    ("MI_Ampel_B_Gelb", "B_Yellow", COLOR_YELLOW, OFF_YELLOW),
    ("MI_Ampel_B_Gruen", "B_Green", COLOR_GREEN, OFF_GREEN),
    ("MI_Ampel_PedA_Rot", "PedA_Red", COLOR_RED, OFF_RED),
    ("MI_Ampel_PedA_Gruen", "PedA_Green", COLOR_GREEN, OFF_GREEN),
    ("MI_Ampel_PedB_Rot", "PedB_Red", COLOR_RED, OFF_RED),
    ("MI_Ampel_PedB_Gruen", "PedB_Green", COLOR_GREEN, OFF_GREEN),
]

mis = {}
for mi_name, channel, sig_col, off_col in mi_specs:
    mi = ensure_asset(PACKAGE_DIR, mi_name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, mat)
    mel.clear_all_material_instance_parameters(mi)
    mel.set_material_instance_scalar_parameter_value(mi, f"W_{channel}", 1.0)
    mel.set_material_instance_vector_parameter_value(mi, "SignalColor", sig_col)
    mel.set_material_instance_vector_parameter_value(mi, "OffTint", off_col)
    mel.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi, False)
    mis[mi_name] = mi

print("CREATED MIs:", len(mis))

# 4. Discover all 54 traffic light actors, cluster by intersection (r=4500 cm), assign Axis A vs B
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
all_actors = actor_sub.get_all_level_actors()

ampel_actors = []
for a in all_actors:
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        sm = c.static_mesh
        if sm and "ampeln_v5" in sm.get_path_name().lower():
            loc = a.get_actor_location()
            rot = a.get_actor_rotation()
            ampel_actors.append({
                "actor": a,
                "comp": c,
                "sm": sm,
                "sm_name": sm.get_name(),
                "label": a.get_actor_label(),
                "x": loc.x, "y": loc.y, "z": loc.z,
                "yaw": rot.yaw,
                "is_ped": "fussgaenger" in sm.get_name().lower(),
            })
            break

# Union-Find clustering (45m)
n = len(ampel_actors)
parent = list(range(n))
def uf_find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i
def uf_union(a, b):
    parent[uf_find(a)] = uf_find(b)

for i in range(n):
    for j in range(i + 1, n):
        if math.hypot(ampel_actors[i]["x"] - ampel_actors[j]["x"], ampel_actors[i]["y"] - ampel_actors[j]["y"]) < 4500.0:
            uf_union(i, j)

clusters_map = {}
for i, item in enumerate(ampel_actors):
    clusters_map.setdefault(uf_find(i), []).append(item)

clusters = sorted(clusters_map.values(), key=lambda cl: -len(cl))

def mod180(deg):
    return ((deg % 180.0) + 180.0) % 180.0

def ang_diff_180(a, b):
    d = abs(mod180(a) - mod180(b))
    return min(d, 180.0 - d)

assignments = []
counts = {"A": 0, "B": 0, "PedA": 0, "PedB": 0}

for c_idx, cl in enumerate(clusters):
    # Pick reference Axis A orientation: prefer Ampel_Ausleger_Hauptstrasse (main road) if present, else first vehicle light, else first light
    veh = [x for x in cl if not x["is_ped"]]
    ausleger = [x for x in veh if "ausleger" in x["sm_name"].lower()]
    ref_candidates = ausleger if ausleger else (veh if veh else cl)
    # Use the candidate with the most aligned peers within 30 deg as Axis A reference
    best_ref = ref_candidates[0]
    best_score = -1
    for cand in ref_candidates:
        score = sum(1 for other in cl if ang_diff_180(cand["yaw"], other["yaw"]) <= 30.0)
        if score > best_score:
            best_score = score
            best_ref = cand
    ref_theta = mod180(best_ref["yaw"])

    # For standalone pedestrian-only crossings (no vehicle lights), alternate PedA/PedB per cluster for variety
    ped_only = (len(veh) == 0)

    for item in cl:
        diff = ang_diff_180(item["yaw"], ref_theta)
        is_axis_a = (diff <= 45.0)
        if item["is_ped"]:
            if ped_only:
                group = "PedA" if (c_idx % 2 == 0) else "PedB"
            else:
                group = "PedA" if is_axis_a else "PedB"
        else:
            group = "A" if is_axis_a else "B"

        counts[group] += 1
        comp = item["comp"]
        sm = item["sm"]
        comp.modify()
        item["actor"].modify()

        replaced_slots = []
        for s_idx, slot in enumerate(sm.static_materials):
            sname = str(slot.material_slot_name)
            target_mi = None
            if group == "A":
                if sname == "AMP_Licht_Rot": target_mi = mis["MI_Ampel_A_Rot"]
                elif sname == "AMP_Licht_Gelb": target_mi = mis["MI_Ampel_A_Gelb"]
                elif sname == "AMP_Licht_Gruen": target_mi = mis["MI_Ampel_A_Gruen"]
            elif group == "B":
                if sname == "AMP_Licht_Rot": target_mi = mis["MI_Ampel_B_Rot"]
                elif sname == "AMP_Licht_Gelb": target_mi = mis["MI_Ampel_B_Gelb"]
                elif sname == "AMP_Licht_Gruen": target_mi = mis["MI_Ampel_B_Gruen"]
            elif group == "PedA":
                if sname == "AMP_Licht_Rot": target_mi = mis["MI_Ampel_PedA_Rot"]
                elif sname == "AMP_Licht_Gruen": target_mi = mis["MI_Ampel_PedA_Gruen"]
            elif group == "PedB":
                if sname == "AMP_Licht_Rot": target_mi = mis["MI_Ampel_PedB_Rot"]
                elif sname == "AMP_Licht_Gruen": target_mi = mis["MI_Ampel_PedB_Gruen"]

            if target_mi is not None:
                comp.set_material(s_idx, target_mi)
                replaced_slots.append((s_idx, sname, target_mi.get_name()))

        assignments.append({
            "cluster": c_idx + 1,
            "label": item["label"],
            "mesh": item["sm_name"],
            "loc": [round(item["x"], 1), round(item["y"], 1), round(item["z"], 1)],
            "yaw": round(item["yaw"], 1),
            "group": group,
            "slots": replaced_slots,
        })

with open(r"D:\SektorC\Scripts\ge70\ampeln_assignments.json", "w", encoding="utf-8") as f:
    json.dump({"clusters": len(clusters), "counts": counts, "assignments": assignments}, f, indent=2, ensure_ascii=False)

print("ASSIGNED_TOTAL:", len(assignments), "CLUSTERS:", len(clusters), "COUNTS:", counts)

