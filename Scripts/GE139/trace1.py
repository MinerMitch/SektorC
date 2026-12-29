import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(-942108.2, 167468.2, 8000.0), unreal.Vector(-942108.2, 167468.2, 2000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
print("H", h)
if h:
    t = h.to_tuple()
    print("N", len(t))
    for i, v in enumerate(t):
        print(i, v)
# also camera channel
for chname in ["ECC_CAMERA", "ECC_VISIBILITY"]:
    pass
