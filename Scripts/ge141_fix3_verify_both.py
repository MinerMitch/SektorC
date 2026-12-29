import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        print("WASSER_TRANSFORM:", a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d())

# Cross-section of terrain across the Chemnitz river at X=28150 from Y=-4100 to Y=-2700
print("=== CROSS SECTION AT X=28150 ===")
for y in range(-4100, -2600, 100):
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(28150, y, 1200), unreal.Vector(28150, y, -500),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        d = hit.to_tuple()
        lbl = d[9].get_actor_label() if d[9] else 'None'
        print(f"  Y={y:5d}: {lbl} @ Z={d[4].z:.1f}")
    else:
        print(f"  Y={y:5d}: NONE")

# Inspect Power_4 and LinearInterpolate_10 in M_FabWater_Refraction_GE141
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
def dump(expr, depth=0, visited=None):
    if visited is None: visited = set()
    if expr is None or depth > 5: return
    name = expr.get_name()
    cls = expr.get_class().get_name()
    extra = ""
    if cls == 'MaterialExpressionScalarParameter':
        extra = f" param={expr.get_editor_property('parameter_name')} val={expr.get_editor_property('default_value')}"
    elif cls == 'MaterialExpressionTextureSample':
        t = expr.get_editor_property('texture')
        extra = f" tex={t.get_name() if t else None}"
    print("  "*depth + f"{name} ({cls}){extra}")
    if name in visited: return
    visited.add(name)
    for inp in mel.get_inputs_for_material_expression(m, expr):
        dump(inp, depth+1, visited)

bc = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
print("=== BASE COLOR B-BRANCH (Multiply_10 -> Power_4) ===")
for inp in mel.get_inputs_for_material_expression(m, bc):
    if inp.get_name() == 'MaterialExpressionMultiply_10':
        dump(inp, 0)
