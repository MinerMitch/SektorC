import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
res=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    lab = a.get_actor_label()
    if lab.startswith('SM_Salz_GE111_Bush') or lab.startswith('SM_Salz_GE111_Hedge'):
        l = a.get_actor_location()
        sm = a.static_mesh_component.static_mesh
        res.append((lab, sm.get_name() if sm else None, round(l.x), round(l.y), round(l.z)))
res.sort()
for r in res: print(r)
# road actors near
roads=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    lab = a.get_actor_label()
    l = a.get_actor_location()
    if math.hypot(l.x+18000, l.y+6500) < 6000 and any(k in lab.lower() for k in ['strasse','road','fahrbahn','salz']):
        roads.append((lab, round(l.x), round(l.y), round(l.z)))
for r in roads[:40]: print('ROAD', r)
