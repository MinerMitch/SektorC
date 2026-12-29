import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print('pie', les.is_in_play_in_editor())
for cx,cy in ((-14786,-7158),(-15376,-6744)):
  print('=== around', cx, cy)
  for dx in range(-400,401,100):
    row=[]
    for dy in range(-400,401,100):
        x=cx+dx; y=cy+dy
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        s='-'
        for h in hits or []:
            t=h.to_tuple(); nm=t[9].get_actor_label() if t[9] else '?'
            if nm.startswith('BP_'): continue
            s='%s@%d'%(nm[:10], round(t[4].z)); break
        row.append(s)
    print(dx, ' | '.join(row))
