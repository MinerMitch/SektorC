import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lanes = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SektorCTrafficLane):
        lanes.append((a.get_actor_label(), a.get_component_by_class(unreal.SplineComponent)))
def lane_dist(x, y):
    best = 1e9; bl=None
    for lab, sp in lanes:
        p = sp.find_location_closest_to_world_location(unreal.Vector(x, y, 1900), unreal.SplineCoordinateSpace.WORLD)
        d = math.hypot(p.x - x, p.y - y)
        if d < best: best = d; bl = lab
    return round(best), bl[-2:]
rows = []
for a in eas.get_all_level_actors():
    l = a.get_actor_location()
    if ((l.x+16500)**2 + (l.y+7000)**2)**0.5 > 9000: continue
    meshes = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if c.static_mesh: meshes.append(c.static_mesh.get_name())
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if c.static_mesh and ("veh" in c.static_mesh.get_name().lower() or "car" in c.static_mesh.get_name().lower() or "auto" in c.static_mesh.get_name().lower()):
            n = c.get_instance_count()
            for i in range(n):
                t = c.get_instance_transform(i, True)
                t = t[1] if isinstance(t, tuple) else t
                p = t.translation
                if ((p.x+16500)**2 + (p.y+7000)**2)**0.5 < 9000:
                    rows.append((a.get_actor_label(), c.static_mesh.get_name(), round(p.x), round(p.y), round(p.z), round(t.rotation.rotator().yaw,1)))
    if any(("veh" in m.lower() or "car" in m.lower()) for m in meshes) or "Offroad" in a.get_actor_label() or "BP_Auto" in a.get_actor_label():
        rows.append((a.get_actor_label(), ",".join(meshes[:2]), round(l.x), round(l.y), round(l.z), round(a.get_actor_rotation().yaw,1)))
for r in sorted(rows, key=lambda r: r[2]):
    print(r, "lane", lane_dist(r[2], r[3]))
