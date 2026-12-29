import unreal

mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
orig = unreal.load_asset('/Game/WaterPlane/Translucent/Materials/M_TranslucentWater')

for label, mat in [("ORIG", orig), ("OURS", m)]:
    print(f"=== {label} ===")
    print("  stats:", mel.get_statistics(mat))
    for mp_name in ['MP_BASE_COLOR', 'MP_SPECULAR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY', 'MP_REFRACTION']:
        mp = getattr(unreal.MaterialProperty, mp_name)
        node = mel.get_material_property_input_node(mat, mp)
        print(f"  {mp_name}: {node.get_class().get_name() if node else None} ({node.get_name() if node else None})")

# Also trace the straightened pedestrian bridge around (27858, -3227) to find exact clean standing spot for Shot 12
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
for name, x, y in [("Bridge_Center", 27858, -3227), ("Bridge_E", 28200, -3300), ("Bridge_W", 27500, -3150), ("Bank_N", 29200, -3050), ("Bank_S", 29200, -4200)]:
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 2000), unreal.Vector(x, y, -500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    res = [(h.to_tuple()[9].get_actor_label(), round(h.to_tuple()[5].z, 1)) for h in (hits or []) if h.to_tuple()[9]]
    print(f"TRACE {name} ({x},{y}): {res[:3]}")
