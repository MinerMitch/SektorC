import unreal

# Find the exact location of the straightened pedestrian bridge & river bank near (27858, -3227)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if 'ge143' in lbl.lower() or 'fussgaenger' in lbl.lower() or 'bruecke' in lbl.lower():
        loc = a.get_actor_location()
        ori, ext = a.get_actor_bounds(False)
        if abs(ori.x - 28000) < 15000 and abs(ori.y + 3500) < 15000:
            print(f"NEAR_BRIDGE: {lbl} ({a.get_class().get_name()}) loc=({loc.x:.0f},{loc.y:.0f},{loc.z:.0f}) ori=({ori.x:.0f},{ori.y:.0f},{ori.z:.0f}) ext=({ext.x:.0f},{ext.y:.0f},{ext.z:.0f})")

# Trace a grid around (27858, -3227) to find clear open bridge deck or riverbank overlooking the river
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
for x in [27600, 27858, 28100, 28500, 29000, 29500]:
    for y in [-2800, -3227, -3600, -4000]:
        hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 2500), unreal.Vector(x, y, -500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        res = [(h.to_tuple()[9].get_actor_label(), round(h.to_tuple()[5].z, 1)) for h in (hits or []) if h.to_tuple()[9]]
        if res and 'Baum' not in res[0][0]:
            print(f"  OPEN ({x},{y}): {res[:3]}")
