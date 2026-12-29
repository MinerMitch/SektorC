import unreal, math, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-16559.3,-7214.9
res=[]
step=250
for gx in range(-6000,6001,step):
  for gy in range(-6000,6001,step):
    x=cx+gx; y=cy+gy
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,6000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    lst=[]
    for h in (hits or [])[:3]:
        t=h.to_tuple(); comp=t[9]
        own=comp.get_owner().get_actor_label() if comp and comp.get_owner() else '?'
        mn=comp.static_mesh.get_name() if comp and hasattr(comp,'static_mesh') and comp.static_mesh else (comp.get_class().get_name() if comp else '')
        lst.append([own,mn,round(t[4].z)])
    res.append([gx,gy,lst])
json.dump(res, open('C:/Users/heini/ge131b_stage/toptrace.json','w'))
# actors near cars
for a in eas.get_all_level_actors():
    l=a.get_actor_location()
    if math.hypot(l.x+19500,l.y+3100)<4000:
        print('NEAR', a.get_actor_label(), a.get_class().get_name(), round(l.x), round(l.y), round(l.z), a.get_actor_rotation().yaw)

