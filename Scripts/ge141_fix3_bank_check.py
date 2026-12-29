import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()

# Trace grid around the steep right bank beside the bridge (around 28100..28600, -3900..-3100)
print("=== BANK TRACE AROUND BRIDGE ===")
for x in range(28100, 28601, 100):
    for y in range(-3800, -3100, 150):
        hits = unreal.SystemLibrary.line_trace_multi(
            w,
            unreal.Vector(float(x), float(y), 1200.0),
            unreal.Vector(float(x), float(y), -200.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
            True, [], unreal.DrawDebugTrace.NONE, True
        )
        summary = []
        for h in hits:
            t = h.to_tuple()
            loc = t[4]
            act = t[9]
            comp = t[10]
            lbl = act.get_actor_label() if act else "None"
            summary.append(f"{lbl}@Z={loc.z:.1f}")
        if summary:
            print(f"({x},{y}): " + " | ".join(summary))
