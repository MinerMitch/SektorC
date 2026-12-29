import unreal, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
res=[]
step=100
for x in range(-21500,-12499,step):
  for y in range(-10000,-1999,step):
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    lst=[]
    for h in (hits or [])[:4]:
        t=h.to_tuple(); act=t[9]; comp=t[10]
        own=act.get_actor_label() if act else '?'
        mn=''
        try: mn=comp.static_mesh.get_name() if comp.static_mesh else ''
        except Exception: mn=comp.get_class().get_name() if comp else ''
        lst.append([own,mn,round(t[4].z)])
    res.append([x,y,lst])
json.dump(res, open('C:/Users/heini/ge131b_stage/parkscan_now.json','w'))
print('done', len(res))
