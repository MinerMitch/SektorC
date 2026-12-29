import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() != "HISM_GTA_Bruecken_Fussgaenger":
        continue
    c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
    t = c.get_instance_transform(13, True)
    bm = c.get_editor_property("static_mesh")
    md = bm.get_static_mesh_description(0)
    yaw = math.radians(75.37)
    ax = (math.cos(yaw), math.sin(yaw))
    px = (-math.sin(yaw), math.cos(yaw))
    rows = []
    for i in range(md.get_vertex_count()):
        v = unreal.VertexID(i)
        if not md.is_vertex_valid(v): continue
        p = md.get_vertex_position(v)
        wp = t.transform_location(p)
        dx, dy = wp.x-27858, wp.y+3227
        along = dx*ax[0] + dy*ax[1]
        across = dx*px[0] + dy*px[1]
        rows.append((along, across, wp.z, p.x, p.y, p.z))
    print("along range", round(min(r[0] for r in rows),1), round(max(r[0] for r in rows),1))
    print("across range", round(min(r[1] for r in rows),1), round(max(r[1] for r in rows),1))
    # deck vertices local z near 5
    deck = [r for r in rows if 0 <= r[5] <= 8]
    print("deck along", round(min(r[0] for r in deck),1), round(max(r[0] for r in deck),1), "z", round(min(r[2] for r in deck),1), round(max(r[2] for r in deck),1), "n", len(deck))
    # ends deck z
    neg = [r for r in deck if r[0] < min(d[0] for d in deck)+30]
    pos = [r for r in deck if r[0] > max(d[0] for d in deck)-30]
    print("neg end deck z", round(min(r[2] for r in neg),1), round(max(r[2] for r in neg),1), "along", round(min(r[0] for r in neg),1), round(max(r[0] for r in neg),1))
    print("pos end deck z", round(min(r[2] for r in pos),1), round(max(r[2] for r in pos),1), "along", round(min(r[0] for r in pos),1), round(max(r[0] for r in pos),1))
    # underside: local z of bottom of deck
    lows = sorted(set(round(r[5],1) for r in rows))
    print("local z values", lows)

# stone bridge underside estimate
for a in eas.get_all_level_actors():
    if a.get_actor_label() != "HISM_GTA_Bruecken_Stein":
        continue
    c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
    t = c.get_instance_transform(13, True)
    bm = c.get_editor_property("static_mesh")
    md = bm.get_static_mesh_description(0)
    zs = []
    for i in range(md.get_vertex_count()):
        v = unreal.VertexID(i)
        if not md.is_vertex_valid(v): continue
        p = md.get_vertex_position(v)
        wp = t.transform_location(p)
        zs.append((p.z, wp.z))
    print("stone local z", round(min(z[0] for z in zs),1), round(max(z[0] for z in zs),1), "world", round(min(z[1] for z in zs),1), round(max(z[1] for z in zs),1))
