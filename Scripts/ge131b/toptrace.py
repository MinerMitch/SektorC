import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-16559.3,-7214.9
for gx in range(-6000,6001,500):
  for gy in range(-6000,6001,500):
    x=cx+gx; y=cy+gy
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    names=[]
    for h in hits or []:
        t=h.to_tuple(); comp=t[9]
        try: own=comp.get_owner().get_actor_label()
        except Exception: own='?'
        mn=comp.static_mesh.get_name() if comp and hasattr(comp,'static_mesh') and comp.static_mesh else ''
        names.append("%s:%s@%d"%(own,mn,round(t[4].z)))
    if names: print(gx,gy,names[:3])

