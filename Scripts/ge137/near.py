import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label()=='SektorC_DayNightManager':
        a.set_time_of_day(13.0)
        print('TIME', a.get_formatted_time_string())
px, py = -16559.0, -7214.0
res = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if not sm or 'GE137' not in sm.get_name(): continue
        n = c.get_instance_count()
        for i in range(n):
            t = c.get_instance_transform(i, True)
            l = t.translation
            d = math.hypot(l.x-px, l.y-py)
            if d < 25000:
                res.append((round(d), sm.get_name(), a.get_actor_label(), i, round(l.x), round(l.y), round(l.z), round(t.scale3d.z,2)))
res.sort()
for r in res[:40]: print(r)
print('near count', len(res))
