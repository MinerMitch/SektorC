import unreal, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
res=[]
step=50
for x in range(-18500,-13499,step):
  for y in range(-9000,-3999,step):
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,1500), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    lst=[]
    for h in (hits or [])[:3]:
        t=h.to_tuple(); act=t[9]
        lst.append([act.get_actor_label() if act else '?', round(t[4].z)])
    res.append([x,y,lst])
json.dump(res, open('C:/Users/heini/ge131b_stage/groundlow.json','w'))
print('done', len(res))
