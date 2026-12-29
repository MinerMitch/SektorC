import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(-19000,-4000,6000), unreal.Vector(-19000,-4000,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
t=hits[0].to_tuple()
for i,v in enumerate(t): print(i, type(v).__name__, str(v)[:120])
print(hits[0].to_dict().keys())

