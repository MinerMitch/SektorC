import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
cx, cy, R = 27858.0, -3227.0, 7000.0
for a in eas.get_all_level_actors():
    label = a.get_actor_label()
    loc = a.get_actor_location()
    d = math.hypot(loc.x-cx, loc.y-cy)
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    if comps:
        for c in comps:
            m = c.get_editor_property('static_mesh')
            mn = m.get_name() if m else None
            n = c.get_instance_count()
            near = []
            for i in range(n):
                t = c.get_instance_transform(i, True)
                p = t.translation
                dd = math.hypot(p.x-cx, p.y-cy)
                if dd < 9000:
                    r = t.rotation.rotator()
                    s = t.scale3d
                    near.append((i, round(p.x), round(p.y), round(p.z), "rpy", round(r.roll,2), round(r.pitch,2), round(r.yaw,2), "s", round(s.x,3), round(s.y,3), round(s.z,3)))
            if near or any(k in label for k in ('Brueck','Bridge','Wasser','Weg','Pfad')):
                print("HISM", label, c.get_name(), mn, "count", n, "near", len(near))
                for x in near:
                    print("   ", x)
    else:
        if d < 15000 or any(k in label for k in ('Brueck','Bridge','Wasser','Weg','Pfad','Kies','Player')):
            rot = a.get_actor_rotation()
            mesh = ""
            try:
                for c in a.get_components_by_class(unreal.StaticMeshComponent):
                    mm = c.get_editor_property('static_mesh')
                    if mm:
                        mesh += mm.get_path_name() + " "
            except Exception:
                pass
            print("ACT", round(d), label, a.get_class().get_name(), round(loc.x), round(loc.y), round(loc.z), "rpy", round(rot.roll,2), round(rot.pitch,2), round(rot.yaw,2), mesh)
