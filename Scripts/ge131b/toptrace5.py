import unreal, math, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
cx,cy=-16559.3,-7214.9
res=[]
step=200
for gx in range(-5500,5501,step):
  for gy in range(-5500,5501,step):
    x=cx+gx; y=cy+gy
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    lst=[]
    for h in (hits or [])[:4]:
        t=h.to_tuple(); act=t[9]; comp=t[10]
        own=act.get_actor_label() if act else '?'
        mn=''
        try: mn=comp.static_mesh.get_name() if comp.static_mesh else ''
        except Exception: mn=comp.get_class().get_name() if comp else ''
        lst.append([own,mn,round(t[4].z)])
    res.append([gx,gy,lst])
json.dump(res, open('C:/Users/heini/ge131b_stage/toptrace5.json','w'))
print('done', len(res))

