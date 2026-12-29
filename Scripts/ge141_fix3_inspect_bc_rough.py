import unreal

mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')

# Dump all expressions connected to MP_BASE_COLOR, MP_ROUGHNESS, MP_OPACITY (2 levels deep)
def dump_tree(expr, depth=0, visited=None):
    if visited is None:
        visited = set()
    if expr is None or depth > 3:
        return
    name = expr.get_name()
    cls = expr.get_class().get_name()
    extra = ""
    if cls == 'MaterialExpressionScalarParameter':
        extra = f" param={expr.get_editor_property('parameter_name')} val={expr.get_editor_property('default_value')}"
    elif cls == 'MaterialExpressionVectorParameter':
        extra = f" param={expr.get_editor_property('parameter_name')}"
    elif cls == 'MaterialExpressionTextureSample':
        t = expr.get_editor_property('texture')
        extra = f" tex={t.get_name() if t else None}"
    elif cls == 'MaterialExpressionConstant':
        extra = f" r={expr.get_editor_property('r')}"
    elif cls == 'MaterialExpressionCustom':
        extra = f" code={expr.get_editor_property('code')[:120]}"
    print("  " * depth + f"{name} ({cls}){extra}")
    if name in visited:
        return
    visited.add(name)
    for inp in mel.get_inputs_for_material_expression(m, expr):
        dump_tree(inp, depth + 1, visited)

for prop in [
    unreal.MaterialProperty.MP_BASE_COLOR,
    unreal.MaterialProperty.MP_ROUGHNESS,
    unreal.MaterialProperty.MP_OPACITY,
]:
    print(f"=== {prop} ===")
    n = mel.get_material_property_input_node(m, prop)
    dump_tree(n, 0)

# Also check what Landscape material & Z values exist right along the right bank in Shot 15:
# Camera at (27560, -3420, 520) looking at (28150, -3340, 295)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("=== RIGHT BANK TRACE (X=27800..28350, Y=-3650..-3400) ===")
for x in [27850, 27950, 28050, 28150, 28250]:
    row = []
    for y in [-3650, -3550, -3450, -3350]:
        hit = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(x, y, 1200), unreal.Vector(x, y, -200),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True
        )
        if hit:
            d = hit.to_tuple()
            a = d[9]
            lbl = a.get_actor_label() if a else 'None'
            row.append(f"y={y}:{lbl}@{d[4].z:.1f}")
        else:
            row.append(f"y={y}:NONE")
    print(f"  x={x}: " + " | ".join(row))
