import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lanes = {}
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SektorCTrafficLane):
        sp = a.get_component_by_class(unreal.SplineComponent)
        n = sp.get_number_of_spline_points()
        L = sp.get_spline_length()
        pts = []
        for i in range(n):
            p = sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
            pts.append((round(p.x), round(p.y), round(p.z)))
        lanes[a.get_actor_label()] = a
        print("LANE", a.get_actor_label(), "name", a.get_editor_property("lane_name"), "pts", n, "len_m", round(L/100), "closed", sp.is_closed_loop(), "limit", a.get_editor_property("speed_limit_cm_s"))
        print("    ", pts)
    if isinstance(a, unreal.SektorCTrafficManager):
        print("MGR", a.get_actor_label(), [(p, a.get_editor_property(p)) for p in ["near_lod_distance_cm", "mid_lod_distance_cm"] if True])
from collections import Counter
cnt = Counter()
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SektorCTrafficVehicle):
        ln = a.get_editor_property("assigned_lane")
        cnt[ln.get_actor_label() if ln else None] += 1
        m = a.get_component_by_class(unreal.StaticMeshComponent)
        print("VEH", a.get_actor_label(), "lane", ln.get_actor_label() if ln else None, "dist", round(a.get_editor_property("distance_along_lane")), "mesh", m.static_mesh.get_name() if m.static_mesh else None, "coll", m.get_collision_enabled(), "gz", a.get_editor_property("ground_z_offset_cm"))
print(cnt)
