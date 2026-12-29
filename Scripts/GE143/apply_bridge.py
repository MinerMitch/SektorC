import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
yaw_deg = 75.37
yaw = math.radians(yaw_deg)
ax = (math.cos(yaw), math.sin(yaw))

for a in eas.get_all_level_actors():
    if a.get_actor_label() != "HISM_GTA_Bruecken_Fussgaenger":
        continue
    c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
    t = c.get_instance_transform(13, True)
    r = t.rotation.rotator()
    print("BEFORE", t.translation, "rpy", r.roll, r.pitch, r.yaw, "scale", t.scale3d)
    old_scale_x = t.scale3d.x
    ratio = 1084.0 / 868.8
    new_scale_x = old_scale_x * ratio
    shift = -107.7
    new_loc = unreal.Vector(
        t.translation.x + ax[0]*shift,
        t.translation.y + ax[1]*shift,
        t.translation.z + 127.0,
    )
    new_rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=r.yaw)
    new_scale = unreal.Vector(new_scale_x, t.scale3d.y, t.scale3d.z)
    nt = unreal.Transform(location=new_loc, rotation=new_rot, scale=new_scale)
    ok = c.update_instance_transform(13, nt, True, True, True)
    print("update", ok)
    t2 = c.get_instance_transform(13, True)
    r2 = t2.rotation.rotator()
    print("AFTER", t2.translation, "rpy", r2.roll, r2.pitch, r2.yaw, "scale", t2.scale3d)

    bm = c.get_editor_property("static_mesh")
    md = bm.get_static_mesh_description(0)
    rows = []
    for i in range(md.get_vertex_count()):
        v = unreal.VertexID(i)
        if not md.is_vertex_valid(v): continue
        p = md.get_vertex_position(v)
        wp = t2.transform_location(p)
        dx, dy = wp.x - 27858, wp.y + 3227
        along = dx*ax[0] + dy*ax[1]
        rows.append((along, wp.z, p.z))
    deck = [rw for rw in rows if 0 <= rw[2] <= 8]
    print("deck along", round(min(x[0] for x in deck),1), round(max(x[0] for x in deck),1), "z", round(min(x[1] for x in deck),1), round(max(x[1] for x in deck),1))
    print("all z", round(min(x[1] for x in rows),1), round(max(x[1] for x in rows),1))

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("saved")
