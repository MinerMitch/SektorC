import unreal
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')

for prop_name in ['MP_BASE_COLOR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY', 'MP_REFRACTION']:
    prop = getattr(unreal.MaterialProperty, prop_name)
    node = mel.get_material_property_input_node(m, prop)
    ins = mel.get_inputs_for_material_expression(m, node) if node else []
    print(f"{prop_name} -> {node.get_name() if node else None} | inputs={[x.get_name() if x else None for x in ins]}")

# Trace MP_NORMAL tree 4 levels deep
def trace(node, depth=0):
    if not node or depth > 5: return
    ins = mel.get_inputs_for_material_expression(m, node)
    print("  " * depth + f"{node.get_name()} ({type(node).__name__}) <- {[x.get_name() if x else None for x in ins]}")
    for x in ins:
        if x: trace(x, depth + 1)

n0 = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
print("=== TRACE MP_NORMAL ===")
trace(n0)
