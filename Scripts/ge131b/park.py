import unreal, math, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
res=[]
for x in range(-18500,-13499,100):
  for y in range(-9000,-5499,100):
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,5000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    lst=[]
    for h in (hits or [])[:3]:
        t=h.to_tuple(); act=t[9]; comp=t[10]
        own=act.get_actor_label() if act else '?'
        lst.append([own,round(t[4].z)])
    res.append([x,y,lst])
json.dump(res, open('C:/Users/heini/ge131b_stage/park.json','w'))
for a in eas.get_all_level_actors():
    l=a.get_actor_location()
    if -19000<l.x<-13000 and -9500<l.y<-5000 and not a.get_actor_label().startswith('SM_Salz_GE111_Hedge'):
        o,e=a.get_actor_bounds(False)
        print('A', a.get_actor_label(), a.get_class().get_name(), round(l.x), round(l.y), round(l.z), round(a.get_actor_rotation().yaw,1), 'ext', round(e.x), round(e.y), round(e.z))
print('done')

