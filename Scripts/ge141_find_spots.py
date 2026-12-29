import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SektorC_DayNightManager':
        print("DayNight props:", [p for p in dir(a) if 'time' in p.lower() or 'hour' in p.lower() or 'day' in p.lower()])

def trace_z(x, y):
    start = unreal.Vector(x, y, 5000.0)
    end = unreal.Vector(x, y, -2000.0)
    hits = unreal.SystemLibrary.line_trace_multi(
        world, start, end,
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    res = []
    for h in (hits or []):
        t = h.to_tuple()
        # (blocking_hit, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_component, ...)
        imp = t[5]
        act = t[9]
        if act:
            res.append((act.get_actor_label(), round(imp.z, 1)))
    return res[:6]

spots = [
    ("Schlossteich_Promenade_Bench02", 21402, 17516),
    ("Schlossteich_Promenade_Edge", 19500, 17000),
    ("Schlossteich_Center", 13230, 13162),
    ("Bridge_Stein_13", 32172, -4166),
    ("Bridge_Stein_13_Road_E", 33200, -4166),
    ("Bridge_Stein_13_Road_W", 31000, -4166),
    ("Bridge_Stein_13_Road_N", 32172, -3200),
    ("Bridge_Stein_13_Road_S", 32172, -5200),
    ("Bridge_Fuss_13", 27858, -3227),
    ("Bridge_Stein_0", 59131, 22405),
    ("Bridge_Stein_2", 32456, 56454),
]
for name, x, y in spots:
    print(f"SPOT {name} ({x},{y}):", trace_z(x, y))
