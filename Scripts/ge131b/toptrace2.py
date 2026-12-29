import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-16559.3,-7214.9
for gx in range(-6000,6001,400):
  row=''
  for gy in range(-6000,6001,400):
    x=cx+gx; y=cy+gy
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    s='.'
    if hits:
        t=hits[0].to_tuple(); comp=t[9]
        try: own=comp.get_owner().get_actor_label()
        except Exception: own='?'
        mn=comp.static_mesh.get_name() if comp and hasattr(comp,'static_mesh') and comp.static_mesh else comp.get_class().get_name()
        s=(own+'|'+mn)[:0] or '#'
        key=own+'|'+mn
        row+= '%d,%d=%s@%d ; '%(gx,gy,key,round(t[4].z))
  if row: print(row)

