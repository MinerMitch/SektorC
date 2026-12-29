import unreal
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')

def trace(node, depth=0):
    if not node or depth > 8: return
    ins = mel.get_inputs_for_material_expression(m, node)
    print("  " * depth + f"{node.get_name()} ({type(node).__name__}) <- {[x.get_name() if x else None for x in ins]}")
    for x in ins:
        if x: trace(x, depth + 1)

for e in mel.get_material_expressions(m):
    if isinstance(e, unreal.MaterialExpressionTextureSample):
        print("=== TS:", e.get_name(), "tex=", e.get_editor_property('texture').get_name(), "stype=", e.get_editor_property('sampler_type'))
        trace(e)
