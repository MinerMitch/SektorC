
import unreal
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

m_leaf = EAL.load_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic")

# Find our existing SnowMask chain: BaseColor -> Lerp_bc -> Alpha is snow_mask -> A is sat -> mul_c -> sub_t -> nz_add -> A is mask_b (VertexNormalWS.B)
lerp_bc = MEL.get_material_property_input_node(m_leaf, unreal.MaterialProperty.MP_BASE_COLOR)
bc_inputs = MEL.get_inputs_for_material_expression(m_leaf, lerp_bc)
# Traverse to find MaterialExpressionComponentMask connected to MaterialExpressionVertexNormalWS
visited = set()
stack = list(bc_inputs)
mask_b = None
nz_add = None
while stack:
    n = stack.pop()
    if not n or n in visited: continue
    visited.add(n)
    ins = MEL.get_inputs_for_material_expression(m_leaf, n)
    for ch in ins:
        if isinstance(ch, unreal.MaterialExpressionComponentMask):
            ch_ins = MEL.get_inputs_for_material_expression(m_leaf, ch)
            if any(isinstance(x, unreal.MaterialExpressionVertexNormalWS) for x in ch_ins):
                mask_b = ch
                nz_add = n
                break
    if mask_b: break
    stack.extend(ins)

if mask_b and nz_add:
    tss = MEL.create_material_expression(m_leaf, unreal.MaterialExpressionTwoSidedSign, 180, 480)
    mul_ts = MEL.create_material_expression(m_leaf, unreal.MaterialExpressionMultiply, 280, 560)
    MEL.connect_material_expressions(mask_b, "", mul_ts, "A")
    MEL.connect_material_expressions(tss, "", mul_ts, "B")
    MEL.connect_material_expressions(mul_ts, "", nz_add, "A")
    MEL.recompile_material(m_leaf)
    stats = MEL.get_statistics(m_leaf)
    EAL.save_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic")
    print("TWO_SIDED_SNOW_OK! pixel_instructions=", stats.num_pixel_shader_instructions)
else:
    print("WARN: mask_b/nz_add not found")

for p, amt, th, cont in [
    ("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Winter", 0.78, 0.35, 4.0),
    ("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Kiefer_Winter", 0.75, 0.38, 4.0),
]:
    mi = EAL.load_asset(p)
    MEL.set_material_instance_scalar_parameter_value(mi, "SnowAmount", amt)
    MEL.set_material_instance_scalar_parameter_value(mi, "SnowThreshold", th)
    MEL.set_material_instance_scalar_parameter_value(mi, "SnowContrast", cont)
    MEL.update_material_instance(mi)
    EAL.save_asset(p)

