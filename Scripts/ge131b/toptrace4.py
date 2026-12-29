import unreal, math, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-16559.3,-7214.9
res=[]
step=200
for gx in range(-5500,5501,step):
  for gy in range(-5500,5501,step):
    x=cx+gx; y=cy+gy
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    lst=[]
    for h in (hits or [])[:4]:
        t=h.to_tuple(); comp=t[9]
        own='?'
        try:
            o=comp.get_outer()
            while o and not isinstance(o, unreal.Actor): o=o.get_outer()
            own=o.get_actor_label() if o else '?'
        except Exception as e: own='err'
        mn=''
        try: mn=comp.static_mesh.get_name()
        except Exception: mn=comp.get_class().get_name()
        lst.append([own,mn,round(t[4].z)])
    res.append([gx,gy,lst])
json.dump(res, open('C:/Users/heini/ge131b_stage/toptrace4.json','w'))
print(res[len(res)//2])

