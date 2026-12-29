import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

# Grid sample SC_Landscape_Schlossberg (-65000..65000 step 5000) to see where terrain Z < 350
low_points = []
for x in range(-65000, 65001, 5000):
    for y in range(-65000, 65001, 5000):
        hits = unreal.SystemLibrary.line_trace_multi(
            world, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000),
            unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True
        )
        ls_z = None
        other = []
        for h in (hits or []):
            t = h.to_tuple()
            act = t[9]
            if not act: continue
            lbl = act.get_actor_label()
            z = round(t[5].z, 1)
            if lbl == 'SC_Landscape_Schlossberg':
                ls_z = z
            else:
                other.append((lbl, z))
        if ls_z is not None and ls_z < 350.0:
            low_points.append((x, y, ls_z, other[:2]))

print(f"LOW_POINTS (Z < 350): {len(low_points)}")
for p in low_points[:40]:
    print(" ", p)

# Also sample fine shoreline profile from East Promenade (19800, 17000) west into Schlossteich (17500, 17000)
print("=== EAST SHORELINE PROFILE (Y=17000) ===")
for x in range(17500, 20001, 250):
    hits = unreal.SystemLibrary.line_trace_multi(
        world, unreal.Vector(x, 17000, 2000), unreal.Vector(x, 17000, -500),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True
    )
    res = [(h.to_tuple()[9].get_actor_label(), round(h.to_tuple()[5].z, 1)) for h in (hits or []) if h.to_tuple()[9]]
    print(f"  X={x}: {res[:3]}")
